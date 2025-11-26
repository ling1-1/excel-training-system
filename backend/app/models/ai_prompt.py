#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI提示词模板模型
"""

from app.extensions import db
from app.models.base import BaseModel, TimestampMixin
from datetime import datetime


class AIPromptTemplate(BaseModel, TimestampMixin):
    """AI提示词模板模型"""
    
    __tablename__ = 'ai_prompt_templates'
    
    template_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    template_name = db.Column(db.String(255), nullable=False, comment='模板名称')
    template_code = db.Column(db.String(100), unique=True, nullable=False, comment='模板代码')
    template_category = db.Column(db.String(50), comment='模板分类')
    
    # 提示词内容
    prompt_content = db.Column(db.Text, nullable=False, comment='提示词内容（支持变量替换）')
    system_prompt = db.Column(db.Text, comment='系统提示词（可选）')
    
    # 变量说明
    variables = db.Column(db.JSON, comment='可用变量列表')
    
    # 返回格式要求
    expected_format = db.Column(db.JSON, comment='期望的返回JSON格式')
    
    # 版本控制
    version = db.Column(db.String(20), default='1.0', comment='版本号')
    is_default = db.Column(db.Boolean, default=False, comment='是否为默认模板')
    
    # 状态
    status = db.Column(
        db.Enum('active', 'inactive', 'archived', name='template_status'),
        default='active'
    )
    
    # 创建者
    created_by = db.Column(
        db.BigInteger,
        db.ForeignKey('users.user_id'),
        comment='创建者ID'
    )
    
    # 使用统计
    usage_count = db.Column(db.Integer, default=0, comment='使用次数')
    success_count = db.Column(db.Integer, default=0, comment='成功次数')
    last_used_at = db.Column(db.DateTime, comment='最后使用时间')
    
    # 索引
    __table_args__ = (
        db.Index('idx_template_code', 'template_code'),
        db.Index('idx_category', 'template_category'),
        db.Index('idx_status', 'status'),
        db.Index('idx_is_default', 'is_default'),
    )
    
    def to_dict(self, include_content=False):
        """转换为字典"""
        data = {
            'template_id': self.template_id,
            'template_name': self.template_name,
            'template_code': self.template_code,
            'template_category': self.template_category,
            'version': self.version,
            'is_default': self.is_default,
            'status': self.status,
            'usage_count': self.usage_count,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_content:
            data['prompt_content'] = self.prompt_content
            data['system_prompt'] = self.system_prompt
            data['variables'] = self.variables
            data['expected_format'] = self.expected_format
        
        return data
    
    def increment_usage(self, success=True):
        """增加使用统计"""
        self.usage_count += 1
        if success:
            self.success_count += 1
        self.last_used_at = datetime.now()
        db.session.commit()
    
    def __repr__(self):
        return f'<AIPromptTemplate {self.template_name}>'


class SystemConfig(BaseModel, TimestampMixin):
    """系统配置模型"""
    
    __tablename__ = 'system_config'
    
    config_key = db.Column(db.String(100), primary_key=True)
    config_value = db.Column(db.Text, comment='配置值')
    config_type = db.Column(
        db.Enum('string', 'int', 'boolean', 'json', name='config_type'),
        default='string'
    )
    config_description = db.Column(db.Text, comment='配置描述')
    is_public = db.Column(db.Boolean, default=False, comment='是否公开（前端可见）')
    
    updated_by = db.Column(db.BigInteger, comment='更新人')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'config_key': self.config_key,
            'config_value': self.config_value,
            'config_type': self.config_type,
            'config_description': self.config_description,
            'is_public': self.is_public
        }
    
    def __repr__(self):
        return f'<SystemConfig {self.config_key}>'
