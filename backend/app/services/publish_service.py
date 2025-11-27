#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布管理服务
"""

from datetime import datetime
from app.extensions import db
from app.models import Experiment, ExperimentStep
from app.utils.exceptions import PublishError, ResourceNotFoundError
from typing import Dict


class PublishService:
    """实验发布管理服务"""
    
    @staticmethod
    def publish_experiment(experiment_id: int, user_id: int) -> Experiment:
        """
        发布实验
        
        验证规则:
        1. 实验必须存在且状态为draft
        2. 至少包含1个步骤
        3. 所有步骤都必须有标准答案图片
        
        Args:
            experiment_id: 实验ID
            user_id: 发布者ID
        
        Returns:
            更新后的实验对象
        """
        # 1. 查询实验
        experiment = Experiment.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).first()
        
        if not experiment:
            raise ResourceNotFoundError("实验不存在")
        
        # 2. 验证状态
        if experiment.status != 'draft':
            raise PublishError(f"只能发布草稿状态的实验（当前状态: {experiment.status}）")
        
        # 3. 验证步骤数量
        steps = ExperimentStep.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).all()
        
        if len(steps) == 0:
            raise PublishError("实验必须至少包含1个步骤才能发布")
        
        # 4. 验证所有步骤都有标准答案图片
        steps_without_image = [
            step for step in steps
            if not step.standard_image_url and not step.use_multiple_images
        ]
        
        if steps_without_image:
            step_titles = [s.step_title for s in steps_without_image]
            raise PublishError(
                f"以下步骤缺少标准答案图片: {', '.join(step_titles)}"
            )
        
        # 5. 更新状态
        experiment.status = 'active'
        experiment.published_at = datetime.now()
        experiment.published_by = user_id
        
        db.session.commit()
        
        return experiment
    
    @staticmethod
    def archive_experiment(experiment_id: int) -> Experiment:
        """
        归档实验
        
        Args:
            experiment_id: 实验ID
        
        Returns:
            更新后的实验对象
        """
        experiment = Experiment.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).first()
        
        if not experiment:
            raise ResourceNotFoundError("实验不存在")
        
        if experiment.status != 'active':
            raise PublishError("只能归档已发布的实验")
        
        experiment.status = 'archived'
        db.session.commit()
        
        return experiment
    
    @staticmethod
    def activate_experiment(experiment_id: int) -> Experiment:
        """
        重新激活实验
        
        Args:
            experiment_id: 实验ID
        
        Returns:
            更新后的实验对象
        """
        experiment = Experiment.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).first()
        
        if not experiment:
            raise ResourceNotFoundError("实验不存在")
        
        if experiment.status != 'archived':
            raise PublishError("只能激活已归档的实验")
        
        # 重新验证步骤和图片
        steps = ExperimentStep.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).all()
        
        if len(steps) == 0:
            raise PublishError("实验必须至少包含1个步骤")
        
        experiment.status = 'active'
        db.session.commit()
        
        return experiment
    
    @staticmethod
    def validate_experiment_publishable(experiment_id: int) -> Dict:
        """
        验证实验是否可发布
        
        Returns:
            验证结果字典: {'can_publish': bool, 'errors': list}
        """
        errors = []
        
        # 查询实验
        experiment = Experiment.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).first()
        
        if not experiment:
            return {'can_publish': False, 'errors': ['实验不存在']}
        
        # 检查状态
        if experiment.status != 'draft':
            errors.append(f'实验状态不是草稿（当前: {experiment.status}）')
        
        # 检查步骤
        steps = ExperimentStep.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).all()
        
        if len(steps) == 0:
            errors.append('缺少实验步骤')
        else:
            # 检查图片
            for step in steps:
                if not step.standard_image_url and not step.use_multiple_images:
                    errors.append(f'步骤"{step.step_title}"缺少标准答案图片')
        
        return {
            'can_publish': len(errors) == 0,
            'errors': errors
        }
