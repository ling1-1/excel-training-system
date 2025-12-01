#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生端API
"""

from flask import Blueprint, request, g, current_app
from app.models import Experiment, ExperimentStep
from app.services import GradingService, SubmissionService
from app.utils import (
    success_response,
    error_response,
    paginated_response,
    require_auth,
    ValidationError
)

from app.extensions import db
from app.models.submission import UserProgress

bp = Blueprint('student', __name__, url_prefix='/api/v1/student')


@bp.route('/experiments', methods=['GET'])
@require_auth(required_role='student')
def get_experiments():
    """
    获取已发布的实验列表
    
    只返回status='active'的实验
    """
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        difficulty = request.args.get('difficulty')
        
        # 查询已发布的实验
        query = Experiment.query.filter_by(
            status='active',
            is_deleted=False
        )
        
        if difficulty:
            query = query.filter_by(difficulty=difficulty)
        
        # 分页
        pagination = query.order_by(
            Experiment.published_at.desc()
        ).paginate(
            page=page,
            per_page=page_size,
            error_out=False
        )
        
        # 转换为字典
        items = [exp.to_dict(include_steps=False) for exp in pagination.items]
        
        return paginated_response(
            items=items,
            total=pagination.total,
            page=page,
            page_size=page_size,
            message="查询成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"查询实验列表失败: {str(e)}")
        return error_response("查询失败", code=500)


@bp.route('/experiments/<int:exp_id>', methods=['GET'])
@require_auth(required_role=['student'])
def get_experiment_detail(exp_id):
    """获取实验详情（学生端）"""
    try:
        # 获取实验
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            status='active',  # 只能查看已发布的实验
            is_deleted=False
        ).first()

        if not experiment:
            return error_response("实验不存在或未发布", code=404)

        # 获取步骤列表
        steps = ExperimentStep.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).order_by(ExperimentStep.step_order).all()

        # 获取用户进度
        user_id = g.current_user['user_id']
        progress = UserProgress.query.filter_by(
            user_id=user_id,
            experiment_id=exp_id
        ).first()

        # 如果没有进度记录，创建一个
        if not progress:
            progress = UserProgress(
                user_id=user_id,
                experiment_id=exp_id,
                status='in_progress',
                total_steps=len(steps),
                completed_steps=0,
                current_step_order=1 if steps else 0,
                total_score=0
            )
            db.session.add(progress)
            db.session.commit()

        # 组装实验数据
        experiment_data = {
            'experiment_id': experiment.experiment_id,
            'experiment_name': experiment.experiment_name,
            'description': experiment.description,
            'difficulty': experiment.difficulty,
            'estimated_time': experiment.estimated_time,
            'data_file_url': experiment.data_file_url,
            'status': experiment.status,
            'created_at': experiment.created_at.isoformat() if experiment.created_at else None,
            'published_at': experiment.published_at.isoformat() if experiment.published_at else None,

            # 步骤列表
            'steps': [{
                'step_id': step.step_id,
                'step_order': step.step_order,
                'step_type': step.step_type,
                'step_title': step.step_title,
                'requirements': step.requirements,
                'expected_result': step.expected_result,
                'standard_image_url': step.standard_image_url,
                'video_url': step.video_url,
                'video_title': step.video_title,
            } for step in steps],

            # 用户进度
            'progress': {
                'status': progress.status,
                'current_step_order': progress.current_step_order,
                'completed_steps': progress.completed_steps,
                'total_steps': progress.total_steps,
                'total_score': progress.total_score,
                'completion_rate': round(
                    (progress.completed_steps / progress.total_steps * 100) if progress.total_steps > 0 else 0, 2)
            }
        }

        return success_response(
            data=experiment_data,
            message="获取成功"
        )

    except Exception as e:
        current_app.logger.error(f"获取实验详情失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return error_response(f"获取实验详情失败: {str(e)}", code=500)


@bp.route('/submissions', methods=['POST'])
@require_auth(required_role='student')
def submit_work():
    """
    提交作业
    
    请求体:
    {
        "experiment_id": 1,
        "step_id": 5,
        "image_url": "https://tos.../image.png"
    }
    """
    try:
        data = request.get_json()
        
        # 验证参数
        required_fields = ['experiment_id', 'step_id', 'image_url']
        missing = [f for f in required_fields if f not in data]
        if missing:
            raise ValidationError(f"缺少必需参数: {', '.join(missing)}")
        
        experiment_id = data['experiment_id']
        step_id = data['step_id']
        image_url = data['image_url']
        
        # 验证URL格式
        if not image_url.startswith('http'):
            raise ValidationError("无效的图片URL")
        
        # 初始化服务
        grading_service = GradingService(current_app.config)
        submission_service = SubmissionService(grading_service)
        
        # 提交并批改
        result = submission_service.submit_and_grade(
            user_id=g.current_user['user_id'],
            experiment_id=experiment_id,
            step_id=step_id,
            image_url=image_url
        )
        
        return success_response(
            data=result,
            message="提交成功"
        )
    
    except ValidationError as e:
        return error_response(str(e), code=422)
    except Exception as e:
        current_app.logger.error(f"提交作业失败: {str(e)}")
        return error_response(f"提交失败: {str(e)}", code=500)


@bp.route('/progress/<int:exp_id>', methods=['GET'])
@require_auth(required_role='student')
def get_progress(exp_id):
    """获取实验进度"""
    try:
        submission_service = SubmissionService(
            GradingService(current_app.config)
        )
        
        progress = submission_service.get_user_progress(
            g.current_user['user_id'],
            exp_id
        )
        
        return success_response(data=progress, message="查询成功")
    
    except Exception as e:
        current_app.logger.error(f"查询进度失败: {str(e)}")
        return error_response("查询失败", code=500)


@bp.route('/submissions/<int:step_id>/history', methods=['GET'])
@require_auth(required_role='student')
def get_submission_history(step_id):
    """获取步骤的提交历史"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        submission_service = SubmissionService(
            GradingService(current_app.config)
        )
        
        submissions = submission_service.get_step_submissions(
            g.current_user['user_id'],
            step_id,
            limit
        )
        
        return success_response(
            data={'submissions': submissions},
            message="查询成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"查询提交历史失败: {str(e)}")
        return error_response("查询失败", code=500)
