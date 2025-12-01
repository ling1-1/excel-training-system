#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
教师端API - 修复版（移除emoji）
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
    """创建实验（默认草稿状态）"""
    try:
        data = request.get_json()

        if 'experiment_name' not in data:
            raise ValidationError("缺少实验名称")

        experiment = Experiment(
            experiment_name=data['experiment_name'],
            description=data.get('description', ''),
            difficulty=data.get('difficulty', '初级'),
            estimated_time=data.get('estimated_time'),
            status='draft',
            created_by=g.current_user['user_id']
        )

        db.session.add(experiment)
        db.session.flush()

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
        status = request.args.get('status')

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


@bp.route('/experiments/<int:exp_id>', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_experiment_detail(exp_id):
    """获取实验详情（包含步骤和图片）"""
    try:
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            created_by=g.current_user['user_id'],
            is_deleted=False
        ).first()

        if not experiment:
            return error_response("实验不存在或无权限", code=404)

        exp_dict = experiment.to_dict()

        steps = ExperimentStep.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).order_by(ExperimentStep.step_order).all()

        exp_dict['steps'] = []
        for step in steps:
            step_dict = step.to_dict()

            if step.use_multiple_images:
                images = ExperimentStepImage.query.filter_by(
                    step_id=step.step_id
                ).order_by(ExperimentStepImage.image_order).all()
                step_dict['images'] = [img.to_dict() for img in images]
            else:
                step_dict['images'] = []

            exp_dict['steps'].append(step_dict)

        objectives = ExperimentObjective.query.filter_by(
            experiment_id=exp_id
        ).order_by(ExperimentObjective.objective_order).all()
        exp_dict['objectives'] = [obj.objective_text for obj in objectives]

        current_app.logger.info(f"[OK] 获取实验详情成功: exp_id={exp_id}, steps={len(exp_dict['steps'])}")

        return success_response(
            data=exp_dict,
            message="获取成功"
        )

    except Exception as e:
        current_app.logger.error(f"[ERROR] 获取实验详情失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return error_response("获取失败", code=500)


@bp.route('/experiments/<int:exp_id>', methods=['DELETE'])
@require_auth(required_role=['teacher', 'admin'])
def delete_experiment(exp_id):
    """删除实验（软删除）"""
    try:
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            created_by=g.current_user['user_id'],
            is_deleted=False
        ).first()

        if not experiment:
            return error_response("实验不存在或无权限", code=404)

        # 软删除
        experiment.soft_delete(g.current_user['user_id'])

        current_app.logger.info(f"[OK] 实验删除成功: exp_id={exp_id}")

        return success_response(message="删除成功")

    except Exception as e:
        current_app.logger.error(f"[ERROR] 删除实验失败: {str(e)}")
        return error_response("删除失败", code=500)


@bp.route('/experiments/<int:exp_id>/publish', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def publish_experiment(exp_id):
    """发布实验"""
    try:
        current_app.logger.info(f"[START] 开始发布实验: exp_id={exp_id}")

        validation = PublishService.validate_experiment_publishable(exp_id)

        if not validation['can_publish']:
            current_app.logger.warning(f"[FAIL] 实验验证失败: {validation['errors']}")
            return error_response(
                message="实验无法发布",
                code=400,
                errors=validation['errors']
            )

        experiment = PublishService.publish_experiment(
            exp_id,
            g.current_user['user_id']
        )

        current_app.logger.info(f"[OK] 实验发布成功: exp_id={exp_id}")

        return success_response(
            data=experiment.to_dict(),
            message="实验发布成功"
        )

    except PublishError as e:
        current_app.logger.error(f"[ERROR] 发布失败: {str(e)}")
        return error_response(str(e), code=400)
    except Exception as e:
        current_app.logger.error(f"[ERROR] 发布实验异常: {str(e)}")
        import traceback
        traceback.print_exc()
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
    """添加实验步骤"""
    try:
        data = request.get_json()

        current_app.logger.info(f"[START] 收到新增步骤请求: exp_id={exp_id}")

        required = ['step_type', 'step_title', 'requirements']
        missing = [f for f in required if f not in data]
        if missing:
            raise ValidationError(f"缺少必需参数: {', '.join(missing)}")

        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            created_by=g.current_user['user_id'],
            is_deleted=False
        ).first()

        if not experiment:
            return error_response("实验不存在或无权限", code=404)

        max_order = db.session.query(
            db.func.max(ExperimentStep.step_order)
        ).filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).scalar() or 0

        step = ExperimentStep(
            experiment_id=exp_id,
            step_order=max_order + 1,
            step_type=data['step_type'],
            step_title=data['step_title'],
            requirements=data['requirements'],
            expected_result=data.get('expected_result', ''),
            standard_image_url=data.get('standard_image_url'),
            video_url=data.get('video_url'),
            video_title=data.get('video_title'),
            prompt_template_id=data.get('prompt_template_id')
        )

        db.session.add(step)
        db.session.flush()

        step_dict = step.to_dict()
        step_dict['images'] = []

        db.session.commit()

        current_app.logger.info(f"[OK] 步骤添加成功: step_id={step.step_id}")

        return success_response(
            data=step_dict,
            message="步骤添加成功"
        )

    except ValidationError as e:
        db.session.rollback()
        return error_response(str(e), code=422)
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"[ERROR] 添加步骤失败: {str(e)}")
        import traceback
        traceback.print_exc()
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

        experiment = Experiment.query.get(step.experiment_id)
        if experiment.created_by != g.current_user['user_id']:
            return error_response("无权限", code=403)

        data = request.get_json()

        if 'step_title' in data:
            step.step_title = data['step_title']
        if 'requirements' in data:
            step.requirements = data['requirements']
        if 'expected_result' in data:
            step.expected_result = data['expected_result']
        if 'standard_image_url' in data:
            step.standard_image_url = data['standard_image_url']
        if 'video_url' in data:
            step.video_url = data['video_url']
        if 'video_title' in data:
            step.video_title = data['video_title']
        if 'prompt_template_id' in data:
            step.prompt_template_id = data['prompt_template_id']

        db.session.commit()

        step_dict = step.to_dict()
        if step.use_multiple_images:
            images = ExperimentStepImage.query.filter_by(
                step_id=step.step_id
            ).order_by(ExperimentStepImage.image_order).all()
            step_dict['images'] = [img.to_dict() for img in images]
        else:
            step_dict['images'] = []

        return success_response(
            data=step_dict,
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

        experiment = Experiment.query.get(step.experiment_id)
        if experiment.created_by != g.current_user['user_id']:
            return error_response("无权限", code=403)

        step.soft_delete(g.current_user['user_id'])

        return success_response(message="步骤删除成功")

    except Exception as e:
        current_app.logger.error(f"删除步骤失败: {str(e)}")
        return error_response("删除失败", code=500)


@bp.route('/experiments/<int:exp_id>/steps', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_experiment_steps(exp_id):
    """获取实验的所有步骤"""
    try:
        # 验证实验存在
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).first()

        if not experiment:
            return error_response("实验不存在", code=404)

        # 验证权限
        if g.current_user['role'] == 'teacher':
            if experiment.created_by != g.current_user['user_id']:
                return error_response("无权限", code=403)

        # 获取步骤列表
        steps = ExperimentStep.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).order_by(ExperimentStep.step_order).all()

        steps_data = [{
            'step_id': step.step_id,
            'step_order': step.step_order,
            'step_type': step.step_type,
            'step_title': step.step_title,
            'requirements': step.requirements,
            'expected_result': step.expected_result,
            'standard_image_url': step.standard_image_url,
            'video_url': step.video_url,
            'video_title': step.video_title,
            'created_at': step.created_at.isoformat() if step.created_at else None
        } for step in steps]

        return success_response(
            data=steps_data,
            message="获取成功"
        )

    except Exception as e:
        current_app.logger.error(f"获取实验步骤失败: {str(e)}")
        return error_response("获取失败", code=500)