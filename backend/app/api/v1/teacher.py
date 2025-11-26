#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
教师端API
"""

from flask import Blueprint, request, g, current_app
from app.extensions import db
from app.models import (
    Experiment,
    ExperimentStep,
    ExperimentObjective,
    ExperimentStepImage
)
from app.services import PublishService
from app.utils import (
    success_response,
    error_response,
    paginated_response,
    require_auth,
    ValidationError,
    PublishError
)

bp = Blueprint('teacher', __name__, url_prefix='/api/v1/teacher')


@bp.route('/experiments', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def create_experiment():
    """
    创建实验（默认草稿状态）
    
    请求体:
    {
        "experiment_name": "Excel排序练习",
        "description": "学习Excel排序功能",
        "difficulty": "初级",
        "estimated_time": 30,
        "objectives": ["掌握排序对话框", "理解排序规则"]
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需字段
        if 'experiment_name' not in data:
            raise ValidationError("缺少实验名称")
        
        # 创建实验
        experiment = Experiment(
            experiment_name=data['experiment_name'],
            description=data.get('description', ''),
            difficulty=data.get('difficulty', '初级'),
            estimated_time=data.get('estimated_time'),
            status='draft',  # ⭐ 默认草稿状态
            created_by=g.current_user['user_id']
        )
        
        db.session.add(experiment)
        db.session.flush()
        
        # 添加实验目的
        objectives = data.get('objectives', [])
        for i, obj_text in enumerate(objectives, 1):
            objective = ExperimentObjective(
                experiment_id=experiment.experiment_id,
                objective_order=i,
                objective_text=obj_text
            )
            db.session.add(objective)
        
        db.session.commit()
        
        return success_response(
            data=experiment.to_dict(),
            message="实验创建成功"
        )
    
    except ValidationError as e:
        db.session.rollback()
        return error_response(str(e), code=422)
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"创建实验失败: {str(e)}")
        return error_response("创建失败", code=500)


@bp.route('/experiments', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_my_experiments():
    """获取我创建的实验列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        status = request.args.get('status')  # draft/active/archived
        
        # 查询我创建的实验
        query = Experiment.query.filter_by(
            created_by=g.current_user['user_id'],
            is_deleted=False
        )
        
        if status:
            query = query.filter_by(status=status)
        
        pagination = query.order_by(
            Experiment.created_at.desc()
        ).paginate(
            page=page,
            per_page=page_size,
            error_out=False
        )
        
        items = [exp.to_dict() for exp in pagination.items]
        
        return paginated_response(
            items=items,
            total=pagination.total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        current_app.logger.error(f"查询实验列表失败: {str(e)}")
        return error_response("查询失败", code=500)


@bp.route('/experiments/<int:exp_id>/publish', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def publish_experiment(exp_id):
    """
    发布实验
    
    验证规则:
    1. 至少包含1个步骤
    2. 所有步骤都有标准答案图片
    """
    try:
        # 验证是否可发布
        validation = PublishService.validate_experiment_publishable(exp_id)
        
        if not validation['can_publish']:
            return error_response(
                message="实验无法发布",
                code=400,
                errors=validation['errors']
            )
        
        # 发布
        experiment = PublishService.publish_experiment(
            exp_id,
            g.current_user['user_id']
        )
        
        return success_response(
            data=experiment.to_dict(),
            message="实验发布成功"
        )
    
    except PublishError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"发布实验失败: {str(e)}")
        return error_response("发布失败", code=500)


@bp.route('/experiments/<int:exp_id>/archive', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def archive_experiment(exp_id):
    """归档实验"""
    try:
        experiment = PublishService.archive_experiment(exp_id)
        
        return success_response(
            data=experiment.to_dict(),
            message="实验已归档"
        )
    
    except PublishError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"归档实验失败: {str(e)}")
        return error_response("归档失败", code=500)


@bp.route('/experiments/<int:exp_id>/steps', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def add_step(exp_id):
    """
    添加实验步骤
    
    请求体:
    {
        "step_type": "排序",
        "step_title": "按合计排序",
        "requirements": "按合计列升序排列",
        "expected_result": "合计从小到大排列",
        "standard_image_url": "https://tos.../standard.png"
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需字段
        required = ['step_type', 'step_title', 'requirements']
        missing = [f for f in required if f not in data]
        if missing:
            raise ValidationError(f"缺少必需参数: {', '.join(missing)}")
        
        # 验证实验存在且是我创建的
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            created_by=g.current_user['user_id'],
            is_deleted=False
        ).first()
        
        if not experiment:
            return error_response("实验不存在或无权限", code=404)
        
        # 获取当前最大顺序号
        max_order = db.session.query(
            db.func.max(ExperimentStep.step_order)
        ).filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).scalar() or 0
        
        # 创建步骤
        step = ExperimentStep(
            experiment_id=exp_id,
            step_order=max_order + 1,
            step_type=data['step_type'],
            step_title=data['step_title'],
            requirements=data['requirements'],
            expected_result=data.get('expected_result', ''),
            standard_image_url=data.get('standard_image_url'),
            prompt_template_id=data.get('prompt_template_id')
        )
        
        db.session.add(step)
        db.session.commit()
        
        return success_response(
            data=step.to_dict(),
            message="步骤添加成功"
        )
    
    except ValidationError as e:
        db.session.rollback()
        return error_response(str(e), code=422)
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"添加步骤失败: {str(e)}")
        return error_response("添加失败", code=500)


@bp.route('/steps/<int:step_id>', methods=['PUT'])
@require_auth(required_role=['teacher', 'admin'])
def update_step(step_id):
    """更新步骤"""
    try:
        step = ExperimentStep.query.filter_by(
            step_id=step_id,
            is_deleted=False
        ).first()
        
        if not step:
            return error_response("步骤不存在", code=404)
        
        # 验证权限
        experiment = Experiment.query.get(step.experiment_id)
        if experiment.created_by != g.current_user['user_id']:
            return error_response("无权限", code=403)
        
        data = request.get_json()
        
        # 更新字段
        if 'step_title' in data:
            step.step_title = data['step_title']
        if 'requirements' in data:
            step.requirements = data['requirements']
        if 'expected_result' in data:
            step.expected_result = data['expected_result']
        if 'standard_image_url' in data:
            step.standard_image_url = data['standard_image_url']
        if 'prompt_template_id' in data:
            step.prompt_template_id = data['prompt_template_id']
        
        db.session.commit()
        
        return success_response(
            data=step.to_dict(),
            message="步骤更新成功"
        )
    
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"更新步骤失败: {str(e)}")
        return error_response("更新失败", code=500)


@bp.route('/steps/<int:step_id>', methods=['DELETE'])
@require_auth(required_role=['teacher', 'admin'])
def delete_step(step_id):
    """删除步骤（软删除）"""
    try:
        step = ExperimentStep.query.filter_by(
            step_id=step_id,
            is_deleted=False
        ).first()
        
        if not step:
            return error_response("步骤不存在", code=404)
        
        # 验证权限
        experiment = Experiment.query.get(step.experiment_id)
        if experiment.created_by != g.current_user['user_id']:
            return error_response("无权限", code=403)
        
        # 软删除
        step.soft_delete(g.current_user['user_id'])
        
        return success_response(message="步骤删除成功")
    
    except Exception as e:
        current_app.logger.error(f"删除步骤失败: {str(e)}")
        return error_response("删除失败", code=500)
