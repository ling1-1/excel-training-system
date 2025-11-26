#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI提示词管理API
"""

from flask import Blueprint, request, g, current_app
from app.extensions import db
from app.models import AIPromptTemplate
from app.utils import (
    success_response,
    error_response,
    paginated_response,
    require_auth,
    ValidationError
)

bp = Blueprint('prompt', __name__, url_prefix='/api/v1/prompts')


@bp.route('', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_templates():
    """获取提示词模板列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        category = request.args.get('category')
        status = request.args.get('status', 'active')
        
        query = AIPromptTemplate.query.filter_by(status=status)
        
        if category:
            query = query.filter_by(template_category=category)
        
        pagination = query.order_by(
            AIPromptTemplate.created_at.desc()
        ).paginate(
            page=page,
            per_page=page_size,
            error_out=False
        )
        
        items = [t.to_dict(include_content=False) for t in pagination.items]
        
        return paginated_response(
            items=items,
            total=pagination.total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        current_app.logger.error(f"查询提示词列表失败: {str(e)}")
        return error_response("查询失败", code=500)


@bp.route('/<int:template_id>', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_template(template_id):
    """获取提示词详情"""
    try:
        template = AIPromptTemplate.query.get(template_id)
        
        if not template:
            return error_response("模板不存在", code=404)
        
        return success_response(
            data=template.to_dict(include_content=True),
            message="查询成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"查询提示词详情失败: {str(e)}")
        return error_response("查询失败", code=500)


@bp.route('', methods=['POST'])
@require_auth(required_role='admin')
def create_template():
    """
    创建提示词模板（仅管理员）
    
    请求体:
    {
        "template_name": "通用批改模板",
        "template_code": "excel_general",
        "template_category": "general",
        "prompt_content": "你是Excel评估专家...",
        "variables": ["{step_type}", "{requirements}"],
        "expected_format": {...}
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需字段
        required = ['template_name', 'template_code', 'prompt_content']
        missing = [f for f in required if f not in data]
        if missing:
            raise ValidationError(f"缺少必需参数: {', '.join(missing)}")
        
        # 检查代码是否已存在
        existing = AIPromptTemplate.query.filter_by(
            template_code=data['template_code']
        ).first()
        
        if existing:
            return error_response("模板代码已存在", code=400)
        
        # 创建模板
        template = AIPromptTemplate(
            template_name=data['template_name'],
            template_code=data['template_code'],
            template_category=data.get('template_category', 'general'),
            prompt_content=data['prompt_content'],
            system_prompt=data.get('system_prompt'),
            variables=data.get('variables'),
            expected_format=data.get('expected_format'),
            version=data.get('version', '1.0'),
            is_default=data.get('is_default', False),
            status='active',
            created_by=g.current_user['user_id']
        )
        
        db.session.add(template)
        db.session.commit()
        
        return success_response(
            data=template.to_dict(include_content=True),
            message="模板创建成功"
        )
    
    except ValidationError as e:
        db.session.rollback()
        return error_response(str(e), code=422)
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"创建模板失败: {str(e)}")
        return error_response("创建失败", code=500)


@bp.route('/<int:template_id>', methods=['PUT'])
@require_auth(required_role='admin')
def update_template(template_id):
    """更新提示词模板（仅管理员）"""
    try:
        template = AIPromptTemplate.query.get(template_id)
        
        if not template:
            return error_response("模板不存在", code=404)
        
        data = request.get_json()
        
        # 更新字段
        if 'template_name' in data:
            template.template_name = data['template_name']
        if 'prompt_content' in data:
            template.prompt_content = data['prompt_content']
        if 'system_prompt' in data:
            template.system_prompt = data['system_prompt']
        if 'variables' in data:
            template.variables = data['variables']
        if 'expected_format' in data:
            template.expected_format = data['expected_format']
        if 'is_default' in data:
            template.is_default = data['is_default']
        if 'status' in data:
            template.status = data['status']
        
        db.session.commit()
        
        return success_response(
            data=template.to_dict(include_content=True),
            message="模板更新成功"
        )
    
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"更新模板失败: {str(e)}")
        return error_response("更新失败", code=500)


@bp.route('/<int:template_id>/test', methods=['POST'])
@require_auth(required_role=['teacher', 'admin'])
def test_template(template_id):
    """
    测试提示词模板
    
    请求体:
    {
        "student_image_url": "https://...",
        "standard_image_url": "https://...",
        "step_info": {
            "step_type": "排序",
            "step_title": "按合计排序",
            "requirements": "...",
            "expected_result": "..."
        }
    }
    """
    try:
        from app.services import GradingService
        
        data = request.get_json()
        
        # 验证参数
        required = ['student_image_url', 'standard_image_url', 'step_info']
        missing = [f for f in required if f not in data]
        if missing:
            raise ValidationError(f"缺少必需参数: {', '.join(missing)}")
        
        # 初始化批改服务
        grading_service = GradingService(current_app.config)
        
        # 使用指定模板批改
        result = grading_service.grade_submission(
            student_image_url=data['student_image_url'],
            standard_image_url=data['standard_image_url'],
            step_info=data['step_info'],
            prompt_template_id=template_id
        )
        
        return success_response(
            data=result,
            message="测试成功"
        )
    
    except ValidationError as e:
        return error_response(str(e), code=422)
    except Exception as e:
        current_app.logger.error(f"测试模板失败: {str(e)}")
        return error_response(f"测试失败: {str(e)}", code=500)
