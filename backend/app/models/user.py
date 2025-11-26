#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户模型
"""

from app.extensions import db
from app.models.base import BaseModel, SoftDeleteMixin, TimestampMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(BaseModel, SoftDeleteMixin, TimestampMixin):
    """用户模型"""
    
    __tablename__ = 'users'
    
    user_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), unique=True, nullable=False, comment='用户名')
    real_name = db.Column(db.String(100), comment='真实姓名')
    email = db.Column(db.String(255), unique=True, comment='邮箱')
    phone = db.Column(db.String(20), comment='手机号')
    
    # 角色和权限
    role = db.Column(
        db.Enum('student', 'teacher', 'admin', name='user_role'),
        default='student',
        nullable=False,
        comment='角色'
    )
    org_id = db.Column(db.BigInteger, db.ForeignKey('organizations.org_id'), comment='组织ID')
    
    # 认证信息
    password_hash = db.Column(db.String(255), comment='密码哈希')
    external_user_id = db.Column(db.String(100), comment='外部系统用户ID')
    
    # 状态
    status = db.Column(
        db.Enum('active', 'inactive', 'banned', name='user_status'),
        default='active',
        comment='账户状态'
    )
    
    last_login_at = db.Column(db.DateTime, comment='最后登录时间')
    
    # 索引
    __table_args__ = (
        db.Index('idx_username', 'username'),
        db.Index('idx_email', 'email'),
        db.Index('idx_role', 'role'),
        db.Index('idx_external_user_id', 'external_user_id'),
    )
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self, include_sensitive=False):
        """转换为字典"""
        data = {
            'user_id': self.user_id,
            'username': self.username,
            'real_name': self.real_name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None
        }
        
        if not include_sensitive:
            # 不包含敏感信息
            data.pop('email', None)
            data.pop('phone', None)
        
        return data
    
    def __repr__(self):
        return f'<User {self.username}>'


class Organization(BaseModel, SoftDeleteMixin, TimestampMixin):
    """组织模型"""
    
    __tablename__ = 'organizations'
    
    org_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    org_name = db.Column(db.String(255), nullable=False, comment='组织名称')
    org_code = db.Column(db.String(100), unique=True, comment='组织代码')
    org_type = db.Column(
        db.Enum('school', 'company', 'training_center', 'other', name='org_type'),
        default='school'
    )
    parent_org_id = db.Column(db.BigInteger, comment='父组织ID')
    
    # 联系信息
    contact_name = db.Column(db.String(100), comment='联系人')
    contact_email = db.Column(db.String(255), comment='联系邮箱')
    contact_phone = db.Column(db.String(20), comment='联系电话')
    address = db.Column(db.Text, comment='地址')
    
    status = db.Column(
        db.Enum('active', 'inactive', name='org_status'),
        default='active'
    )
    
    def __repr__(self):
        return f'<Organization {self.org_name}>'
