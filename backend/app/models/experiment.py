#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实验模型 - 完全修复所有索引名称冲突
"""

from app.extensions import db
from app.models.base import BaseModel, SoftDeleteMixin, TimestampMixin
from datetime import datetime


class Experiment(BaseModel, SoftDeleteMixin, TimestampMixin):
    """实验模型"""

    __tablename__ = 'experiments'

    experiment_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    experiment_name = db.Column(db.String(255), nullable=False, comment='实验名称')
    description = db.Column(db.Text, comment='实验描述')
    difficulty = db.Column(
        db.Enum('初级', '中级', '高级', name='difficulty_level'),
        default='初级',
        comment='难度等级'
    )
    estimated_time = db.Column(db.Integer, comment='预计完成时间（分钟）')

    # 数据文件（使用TOS URL）
    data_file_name = db.Column(db.String(255), comment='数据文件名')
    data_file_tos_key = db.Column(db.String(500), comment='TOS对象键')
    data_file_url = db.Column(db.Text, comment='数据文件URL')
    data_file_size = db.Column(db.Integer, comment='文件大小（字节）')

    # 创建者和组织
    created_by = db.Column(
        db.BigInteger,
        db.ForeignKey('users.user_id'),
        nullable=False,
        comment='创建者ID'
    )
    org_id = db.Column(
        db.BigInteger,
        db.ForeignKey('organizations.org_id'),
        comment='所属组织ID'
    )

    # 状态（重点：支持草稿/发布/归档）
    status = db.Column(
        db.Enum('draft', 'active', 'archived', name='experiment_status'),
        default='draft',
        comment='状态：草稿/已发布/已归档'
    )
    published_at = db.Column(db.DateTime, comment='发布时间')
    published_by = db.Column(db.BigInteger, comment='发布人ID')

    # 关系
    steps = db.relationship('ExperimentStep', backref='experiment', lazy='dynamic',
                            cascade='all, delete-orphan')
    objectives = db.relationship('ExperimentObjective', backref='experiment',
                                 lazy='dynamic', cascade='all, delete-orphan')

    # ⭐ 修复1：Experiment表索引唯一化
    __table_args__ = (
        db.Index('idx_exp_created_by', 'created_by'),
        db.Index('idx_exp_org_id', 'org_id'),
        db.Index('idx_exp_status', 'status'),
        db.Index('idx_exp_published_at', 'published_at'),
    )

    def to_dict(self, include_steps=False):
        """转换为字典"""
        data = {
            'experiment_id': self.experiment_id,
            'experiment_name': self.experiment_name,
            'description': self.description,
            'difficulty': self.difficulty,
            'estimated_time': self.estimated_time,
            'data_file_name': self.data_file_name,
            'data_file_url': self.data_file_url,
            'status': self.status,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'published_at': self.published_at.isoformat() if self.published_at else None
        }

        if include_steps:
            data['steps'] = [step.to_dict() for step in self.steps if not step.is_deleted]
            data['objectives'] = [obj.objective_text for obj in self.objectives]

        return data

    def __repr__(self):
        return f'<Experiment {self.experiment_name}>'


class ExperimentObjective(BaseModel, TimestampMixin):
    """实验目的模型"""

    __tablename__ = 'experiment_objectives'

    objective_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    experiment_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiments.experiment_id', ondelete='CASCADE'),
        nullable=False
    )
    objective_order = db.Column(db.Integer, nullable=False, comment='顺序号')
    objective_text = db.Column(db.Text, nullable=False, comment='目的描述')

    # ⭐ 修复2：ExperimentObjective表索引唯一化
    __table_args__ = (
        db.Index('idx_objective_exp_id', 'experiment_id'),
        db.Index('idx_objective_exp_order', 'experiment_id', 'objective_order'),
    )

    def __repr__(self):
        return f'<ExperimentObjective {self.objective_id}>'


class ExperimentStep(BaseModel, SoftDeleteMixin, TimestampMixin):
    """实验步骤模型"""

    __tablename__ = 'experiment_steps'

    step_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    experiment_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiments.experiment_id', ondelete='CASCADE'),
        nullable=False
    )
    step_order = db.Column(db.Integer, nullable=False, comment='步骤顺序')

    # 步骤基本信息
    step_type = db.Column(db.String(50), nullable=False, comment='步骤类型')
    step_title = db.Column(db.String(255), nullable=False, comment='步骤标题')
    requirements = db.Column(db.Text, nullable=False, comment='操作要求')
    expected_result = db.Column(db.Text, comment='预期结果描述')

    # 标准答案图片（只存URL）
    standard_image_tos_key = db.Column(db.String(500), comment='标准图片TOS键')
    standard_image_url = db.Column(db.Text, comment='标准图片URL')
    standard_image_size = db.Column(db.Integer, comment='图片大小（字节）')

    # 多图支持
    use_multiple_images = db.Column(db.Boolean, default=False, comment='是否使用多张标准图片')

    # 文本步骤说明
    text_steps = db.Column(db.JSON, comment='文本步骤说明（JSON数组）')

    # 视频教程（只存URL）
    video_tos_key = db.Column(db.String(500), comment='视频TOS键')
    video_url = db.Column(db.Text, comment='视频URL')
    video_title = db.Column(db.String(255), comment='视频标题')
    video_duration = db.Column(db.Integer, comment='视频时长（秒）')
    video_size = db.Column(db.Integer, comment='视频大小（字节）')

    # AI提示词模板关联
    prompt_template_id = db.Column(
        db.BigInteger,
        db.ForeignKey('ai_prompt_templates.template_id'),
        comment='使用的提示词模板ID'
    )

    # 关系
    images = db.relationship('ExperimentStepImage', backref='step', lazy='dynamic',
                             cascade='all, delete-orphan')

    # ⭐ 修复3：ExperimentStep表索引唯一化
    __table_args__ = (
        db.Index('idx_step_exp_id', 'experiment_id'),
        db.Index('idx_step_exp_order', 'experiment_id', 'step_order'),
        db.Index('idx_step_type', 'step_type'),
        db.Index('idx_step_prompt_tpl', 'prompt_template_id'),
    )

    def to_dict(self, include_images=False):
        """转换为字典"""
        data = {
            'step_id': self.step_id,
            'experiment_id': self.experiment_id,
            'step_order': self.step_order,
            'step_type': self.step_type,
            'step_title': self.step_title,
            'requirements': self.requirements,
            'expected_result': self.expected_result,
            'standard_image_url': self.standard_image_url,
            'text_steps': self.text_steps,
            'video_url': self.video_url,
            'video_title': self.video_title,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_images and self.use_multiple_images:
            data['standard_images'] = [
                img.to_dict() for img in self.images.order_by('image_order')
            ]

        return data

    def __repr__(self):
        return f'<ExperimentStep {self.step_title}>'


class ExperimentStepImage(BaseModel, TimestampMixin):
    """步骤标准答案图片模型（多图支持）"""

    __tablename__ = 'experiment_step_images'

    image_id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    step_id = db.Column(
        db.BigInteger,
        db.ForeignKey('experiment_steps.step_id', ondelete='CASCADE'),
        nullable=False
    )
    image_order = db.Column(db.Integer, nullable=False, comment='图片顺序')

    # 图片信息（只存URL）
    image_tos_key = db.Column(db.String(500), nullable=False, comment='图片TOS键')
    image_url = db.Column(db.Text, nullable=False, comment='图片URL')
    image_size = db.Column(db.Integer, comment='图片大小（字节）')
    image_description = db.Column(db.Text, comment='图片说明')
    image_width = db.Column(db.Integer, comment='图片宽度')
    image_height = db.Column(db.Integer, comment='图片高度')

    # ⭐ 修复4：ExperimentStepImage表索引唯一化
    __table_args__ = (
        db.Index('idx_image_step_id', 'step_id'),
        db.Index('idx_image_step_order', 'step_id', 'image_order'),
    )

    def to_dict(self):
        """转换为字典"""
        return {
            'image_id': self.image_id,
            'image_order': self.image_order,
            'image_url': self.image_url,
            'image_description': self.image_description
        }

    def __repr__(self):
        return f'<ExperimentStepImage {self.image_id}>'