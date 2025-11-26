#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础模型 - 包含通用的Mixin类
"""

from datetime import datetime
from app.extensions import db


class SoftDeleteMixin:
    """软删除Mixin"""
    
    is_deleted = db.Column(db.Boolean, default=False, index=True, comment='是否删除')
    deleted_at = db.Column(db.DateTime, nullable=True, comment='删除时间')
    deleted_by = db.Column(db.BigInteger, nullable=True, comment='删除人ID')
    
    def soft_delete(self, user_id):
        """软删除"""
        self.is_deleted = True
        self.deleted_at = datetime.now()
        self.deleted_by = user_id
        db.session.commit()
    
    def restore(self):
        """恢复"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None
        db.session.commit()
    
    @classmethod
    def get_active(cls):
        """获取未删除的记录"""
        return cls.query.filter_by(is_deleted=False)


class TimestampMixin:
    """时间戳Mixin"""
    
    created_at = db.Column(
        db.DateTime, 
        default=datetime.now, 
        nullable=False,
        comment='创建时间'
    )
    updated_at = db.Column(
        db.DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
        comment='更新时间'
    )


class BaseModel(db.Model):
    """抽象基础模型"""
    
    __abstract__ = True
    
    def to_dict(self):
        """转换为字典（子类可重写）"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
    
    def save(self):
        """保存到数据库"""
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        """删除记录"""
        db.session.delete(self)
        db.session.commit()
