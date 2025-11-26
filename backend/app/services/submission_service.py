#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提交服务
"""

import json
from datetime import datetime
from typing import Dict
from app.extensions import db
from app.models import (
    ExperimentStep,
    UserSubmission,
    UserProgress,
    Experiment
)
from app.services.grading_service import GradingService
from app.utils.exceptions import ResourceNotFoundError, ValidationError
from flask import current_app


class SubmissionService:
    """提交服务"""
    
    def __init__(self, grading_service: GradingService):
        """初始化服务"""
        self.grading_service = grading_service
    
    def submit_and_grade(self, user_id: int, experiment_id: int,
                        step_id: int, image_url: str) -> Dict:
        """
        提交作业并批改
        
        Args:
            user_id: 用户ID
            experiment_id: 实验ID
            step_id: 步骤ID
            image_url: 提交的图片URL（TOS URL）
        
        Returns:
            完整的批改结果
        """
        # 1. 验证步骤存在
        step = ExperimentStep.query.filter_by(
            step_id=step_id,
            experiment_id=experiment_id,
            is_deleted=False
        ).first()
        
        if not step:
            raise ResourceNotFoundError("步骤不存在")
        
        if not step.standard_image_url:
            raise ValidationError("该步骤缺少标准答案，无法批改")
        
        # 2. 创建提交记录
        submission = UserSubmission(
            user_id=user_id,
            experiment_id=experiment_id,
            step_id=step_id,
            submitted_image_url=image_url,
            submitted_at=datetime.now()
        )
        
        db.session.add(submission)
        db.session.flush()  # 获取submission_id
        
        try:
            # 3. 调用AI批改
            step_info = {
                'step_type': step.step_type,
                'step_title': step.step_title,
                'requirements': step.requirements,
                'expected_result': step.expected_result or ''
            }
            
            grading_result = self.grading_service.grade_submission(
                student_image_url=image_url,
                standard_image_url=step.standard_image_url,
                step_info=step_info,
                prompt_template_id=step.prompt_template_id
            )
            
            # 4. 保存批改结果
            submission.is_correct = grading_result.get('is_correct')
            submission.confidence = grading_result.get('confidence')
            submission.score = grading_result.get('score', 0)
            submission.error_type = grading_result.get('error_type', '')
            submission.error_details = grading_result.get('error_details', '')
            submission.verification_points = json.dumps(
                grading_result.get('verification_points', []),
                ensure_ascii=False
            )
            submission.suggestions = json.dumps(
                grading_result.get('suggestions', []),
                ensure_ascii=False
            )
            submission.ai_raw_response = grading_result.get('ai_raw_response', '')
            submission.graded_at = datetime.now()
            submission.grading_method = 'ai'
            submission.grading_duration = grading_result.get('grading_duration', 0)
            submission.ai_model_version = current_app.config.get('ARK_MODEL_ENDPOINT')
            
            # 5. 更新用户进度
            self._update_progress(user_id, experiment_id, step, submission)
            
            db.session.commit()
            
            # 6. 返回完整结果
            return {
                'submission_id': submission.submission_id,
                'step_info': {
                    'step_id': step.step_id,
                    'step_order': step.step_order,
                    'step_title': step.step_title
                },
                'grading_result': {
                    'is_correct': submission.is_correct,
                    'confidence': float(submission.confidence) if submission.confidence else None,
                    'score': submission.score,
                    'verification_points': json.loads(submission.verification_points) if submission.verification_points else [],
                    'error_type': submission.error_type,
                    'error_details': submission.error_details,
                    'suggestions': json.loads(submission.suggestions) if submission.suggestions else []
                },
                'submitted_at': submission.submitted_at.isoformat(),
                'graded_at': submission.graded_at.isoformat() if submission.graded_at else None
            }
        
        except Exception as e:
            db.session.rollback()
            raise
    
    def _update_progress(self, user_id: int, experiment_id: int,
                        step: ExperimentStep, submission: UserSubmission):
        """更新用户进度"""
        # 查找或创建进度记录
        progress = UserProgress.query.filter_by(
            user_id=user_id,
            experiment_id=experiment_id
        ).first()
        
        if not progress:
            # 获取总步骤数
            total_steps = ExperimentStep.query.filter_by(
                experiment_id=experiment_id,
                is_deleted=False
            ).count()
            
            progress = UserProgress(
                user_id=user_id,
                experiment_id=experiment_id,
                current_step_order=step.step_order,
                total_steps=total_steps,
                completed_steps=0,
                status='in_progress',
                started_at=datetime.now(),
                last_active_at=datetime.now()
            )
            db.session.add(progress)
        
        # 更新统计
        progress.total_attempts += 1
        progress.last_active_at = datetime.now()
        
        # 如果本次正确，增加完成步骤数
        if submission.is_correct:
            # 检查这个步骤是否之前已经完成过
            previous_correct = UserSubmission.query.filter_by(
                user_id=user_id,
                step_id=step.step_id,
                is_correct=True
            ).filter(
                UserSubmission.submission_id < submission.submission_id
            ).first()
            
            if not previous_correct:
                progress.completed_steps += 1
            
            # 更新得分
            progress.total_score += submission.score
            
            # 检查是否完成所有步骤
            if progress.completed_steps >= progress.total_steps:
                progress.status = 'completed'
                progress.completed_at = datetime.now()
        
        # 更新当前步骤
        if step.step_order > progress.current_step_order:
            progress.current_step_order = step.step_order
    
    def get_user_progress(self, user_id: int, experiment_id: int) -> Dict:
        """获取用户进度"""
        progress = UserProgress.query.filter_by(
            user_id=user_id,
            experiment_id=experiment_id
        ).first()
        
        if not progress:
            # 返回未开始的进度
            experiment = Experiment.query.get(experiment_id)
            if not experiment:
                raise ResourceNotFoundError("实验不存在")
            
            total_steps = ExperimentStep.query.filter_by(
                experiment_id=experiment_id,
                is_deleted=False
            ).count()
            
            return {
                'status': 'not_started',
                'current_step_order': 1,
                'total_steps': total_steps,
                'completed_steps': 0,
                'total_score': 0,
                'completion_rate': 0.0
            }
        
        return {
            'status': progress.status,
            'current_step_order': progress.current_step_order,
            'total_steps': progress.total_steps,
            'completed_steps': progress.completed_steps,
            'total_score': progress.total_score,
            'total_attempts': progress.total_attempts,
            'completion_rate': (progress.completed_steps / progress.total_steps * 100) if progress.total_steps > 0 else 0,
            'started_at': progress.started_at.isoformat() if progress.started_at else None,
            'completed_at': progress.completed_at.isoformat() if progress.completed_at else None,
            'last_active_at': progress.last_active_at.isoformat() if progress.last_active_at else None
        }
    
    def get_step_submissions(self, user_id: int, step_id: int, limit: int = 10) -> list:
        """获取步骤的提交历史"""
        submissions = UserSubmission.query.filter_by(
            user_id=user_id,
            step_id=step_id,
            is_deleted=False
        ).order_by(
            UserSubmission.submitted_at.desc()
        ).limit(limit).all()
        
        return [sub.to_dict() for sub in submissions]
