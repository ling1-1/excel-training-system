#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提交记录和进度模型
"""

from app.extensions import db
from app.models.base import BaseModel, SoftDeleteMixin, TimestampMixin
from datetime import datetime


class UserSubmission(BaseModel, SoftDeleteMixin):
    """学生提交记录模型"""
    
    __tablename__ = 'user_submissions'
    
    submission_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.BigInteger,
        db.ForeignKey('users.user_id'),
        nullable=False
    )
    experiment_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiments.experiment_id', ondelete='CASCADE'),
        nullable=False
    )
    step_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiment_steps.step_id', ondelete='CASCADE'),
        nullable=False
    )
    
    # 提交的图片（只存URL）
    submitted_image_tos_key = db.Column(db.String(500), nullable=False, comment='提交图片TOS键')
    submitted_image_url = db.Column(db.Text, nullable=False, comment='提交图片URL')
    submitted_image_size = db.Column(db.Integer, comment='图片大小（字节）')
    
    # AI批改结果
    is_correct = db.Column(db.Boolean, comment='是否正确（0/1/NULL表示无法判断）')
    confidence = db.Column(db.DECIMAL(5, 4), comment='置信度（0.0000-1.0000）')
    score = db.Column(db.Integer, comment='得分（0-100）')
    feedback_text = db.Column(db.Text, comment='反馈文本')
    error_type = db.Column(db.String(100), comment='错误类型')
    error_details = db.Column(db.Text, comment='错误详情')
    verification_points = db.Column(db.JSON, comment='验证点列表（JSON数组）')
    suggestions = db.Column(db.JSON, comment='改进建议（JSON数组）')
    
    # AI原始返回（调试用）
    ai_raw_response = db.Column(db.Text, comment='AI原始返回JSON')
    
    # 批改信息
    graded_at = db.Column(db.DateTime, comment='批改完成时间')
    grading_method = db.Column(
        db.Enum('ai', 'manual', name='grading_method'),
        default='ai',
        comment='批改方式'
    )
    grading_duration = db.Column(db.Integer, comment='批改耗时（毫秒）')
    ai_model_version = db.Column(db.String(100), comment='AI模型版本')
    
    submitted_at = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False,
        comment='提交时间'
    )
    
    # 索引
    __table_args__ = (
        db.Index('idx_UserSubmission_user_id', 'user_id'),
        db.Index('idx_submission_step_id', 'step_id'),
        db.Index('idx_UserSubmission_experiment_id', 'experiment_id'),
        db.Index('idx_user_step', 'user_id', 'step_id'),
        db.Index('idx_submission_is_correct', 'is_correct'),
        db.Index('idx_submission_submitted_at', 'submitted_at'),
    )
    
    def to_dict(self):
        """转换为字典"""
        import json
        
        return {
            'submission_id': self.submission_id,
            'user_id': self.user_id,
            'experiment_id': self.experiment_id,
            'step_id': self.step_id,
            'submitted_image_url': self.submitted_image_url,
            'is_correct': self.is_correct,
            'confidence': float(self.confidence) if self.confidence else None,
            'score': self.score,
            'feedback_text': self.feedback_text,
            'error_type': self.error_type,
            'error_details': self.error_details,
            'verification_points': json.loads(self.verification_points) if self.verification_points else [],
            'suggestions': json.loads(self.suggestions) if self.suggestions else [],
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'graded_at': self.graded_at.isoformat() if self.graded_at else None,
            'grading_duration': self.grading_duration
        }
    
    def __repr__(self):
        return f'<UserSubmission {self.submission_id}>'


class UserProgress(BaseModel, TimestampMixin):
    """学生进度模型"""
    
    __tablename__ = 'user_progress'

    progress_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.BigInteger,
        db.ForeignKey('users.user_id'),
        nullable=False
    )
    experiment_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiments.experiment_id', ondelete='CASCADE'),
        nullable=False
    )
    
    # 进度信息
    current_step_order = db.Column(db.Integer, default=1, comment='当前步骤顺序')
    total_steps = db.Column(db.Integer, comment='总步骤数')
    completed_steps = db.Column(db.Integer, default=0, comment='已完成步骤数')
    
    # 统计信息
    status = db.Column(
        db.Enum('not_started', 'in_progress', 'completed', name='progress_status'),
        default='not_started'
    )
    total_score = db.Column(db.Integer, default=0, comment='总得分')
    total_attempts = db.Column(db.Integer, default=0, comment='总尝试次数')
    
    # 时间信息
    started_at = db.Column(db.DateTime, comment='开始时间')
    completed_at = db.Column(db.DateTime, comment='完成时间')
    total_duration = db.Column(db.Integer, comment='总耗时（秒）')
    last_active_at = db.Column(db.DateTime, comment='最后活跃时间')
    
    # 唯一约束
    __table_args__ = (
        db.UniqueConstraint('user_id', 'experiment_id', name='uk_user_experiment'),
        db.Index('idx_UserProgress_user_id', 'user_id'),
        db.Index('idx_UserProgress_experiment_id', 'experiment_id'),
        db.Index('idx_progress_status', 'status'),
        db.Index('idx_progress_completed_at', 'completed_at'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'progress_id': self.progress_id,
            'user_id': self.user_id,
            'experiment_id': self.experiment_id,
            'current_step_order': self.current_step_order,
            'total_steps': self.total_steps,
            'completed_steps': self.completed_steps,
            'status': self.status,
            'total_score': self.total_score,
            'total_attempts': self.total_attempts,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'last_active_at': self.last_active_at.isoformat() if self.last_active_at else None
        }
    
    def __repr__(self):
        return f'<UserProgress user={self.user_id} exp={self.experiment_id}>'
