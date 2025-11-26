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
@require_auth(required_role='student')
def get_experiment_detail(exp_id):
    """获取实验详情"""
    try:
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            status='active',
            is_deleted=False
        ).first()
        
        if not experiment:
            return error_response("实验不存在或未发布", code=404)
        
        # 获取用户进度
        submission_service = SubmissionService(
            GradingService(current_app.config)
        )
        progress = submission_service.get_user_progress(
            g.current_user['user_id'],
            exp_id
        )
        
        data = experiment.to_dict(include_steps=True)
        data['progress'] = progress
        
        return success_response(data=data, message="查询成功")
    
    except Exception as e:
        current_app.logger.error(f"查询实验详情失败: {str(e)}")
        return error_response("查询失败", code=500)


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
