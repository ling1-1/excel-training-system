#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计分析API
提供教师和管理员使用的数据统计功能
"""

from flask import Blueprint, request, g, current_app
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from app.extensions import db
from app.models import (
    Experiment, ExperimentStep, UserSubmission,
    UserProgress, User
)
from app.utils import (
    success_response,
    error_response,
    require_auth,
    ValidationError
)

bp = Blueprint('statistics', __name__, url_prefix='/api/v1/statistics')


@bp.route('/overview', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_overview():
    """
    获取系统概览统计
    
    仅教师和管理员可访问
    """
    try:
        # 基础统计
        total_experiments = Experiment.query.filter_by(is_deleted=False).count()
        active_experiments = Experiment.query.filter_by(
            status='active',
            is_deleted=False
        ).count()
        
        total_students = User.query.filter_by(
            role='student',
            is_deleted=False
        ).count()
        
        total_submissions = UserSubmission.query.filter_by(
            is_deleted=False
        ).count()
        
        # 今日统计
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_submissions = UserSubmission.query.filter(
            UserSubmission.submitted_at >= today_start,
            UserSubmission.is_deleted == False
        ).count()
        
        # 本周统计
        week_start = datetime.now() - timedelta(days=7)
        week_submissions = UserSubmission.query.filter(
            UserSubmission.submitted_at >= week_start,
            UserSubmission.is_deleted == False
        ).count()
        
        # 批改成功率
        graded_submissions = UserSubmission.query.filter(
            UserSubmission.is_correct.isnot(None),
            UserSubmission.is_deleted == False
        ).count()
        
        correct_submissions = UserSubmission.query.filter_by(
            is_correct=True,
            is_deleted=False
        ).count()
        
        success_rate = (correct_submissions / graded_submissions * 100) if graded_submissions > 0 else 0
        
        return success_response(
            data={
                'experiments': {
                    'total': total_experiments,
                    'active': active_experiments,
                    'draft': total_experiments - active_experiments
                },
                'students': {
                    'total': total_students,
                    'active_today': _get_active_students_count(today_start)
                },
                'submissions': {
                    'total': total_submissions,
                    'today': today_submissions,
                    'this_week': week_submissions,
                    'success_rate': round(success_rate, 2)
                }
            },
            message="统计数据获取成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"获取概览统计失败: {str(e)}")
        return error_response("获取统计数据失败", code=500)


@bp.route('/experiment/<int:exp_id>', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_experiment_statistics(exp_id):
    """
    获取单个实验的统计数据
    
    包括：参与人数、完成率、平均分等
    """
    try:
        # 验证实验存在
        experiment = Experiment.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).first()
        
        if not experiment:
            return error_response("实验不存在", code=404)
        
        # 如果是教师，验证权限
        if g.current_user['role'] == 'teacher':
            if experiment.created_by != g.current_user['user_id']:
                return error_response("无权限", code=403)
        
        # 参与人数
        participants = UserProgress.query.filter_by(
            experiment_id=exp_id
        ).count()
        
        # 完成人数
        completed = UserProgress.query.filter_by(
            experiment_id=exp_id,
            status='completed'
        ).count()
        
        # 进行中人数
        in_progress = UserProgress.query.filter_by(
            experiment_id=exp_id,
            status='in_progress'
        ).count()
        
        # 平均分
        avg_score = db.session.query(
            func.avg(UserProgress.total_score)
        ).filter_by(
            experiment_id=exp_id
        ).scalar() or 0
        
        # 平均完成时间（已完成的）
        avg_duration = db.session.query(
            func.avg(UserProgress.total_duration)
        ).filter(
            UserProgress.experiment_id == exp_id,
            UserProgress.status == 'completed'
        ).scalar() or 0
        
        # 步骤统计
        steps = ExperimentStep.query.filter_by(
            experiment_id=exp_id,
            is_deleted=False
        ).all()
        
        step_stats = []
        for step in steps:
            # 该步骤的提交次数
            submissions = UserSubmission.query.filter_by(
                step_id=step.step_id,
                is_deleted=False
            ).count()
            
            # 该步骤的正确次数
            correct = UserSubmission.query.filter_by(
                step_id=step.step_id,
                is_correct=True,
                is_deleted=False
            ).count()
            
            # 该步骤的平均分
            step_avg_score = db.session.query(
                func.avg(UserSubmission.score)
            ).filter_by(
                step_id=step.step_id,
                is_deleted=False
            ).scalar() or 0
            
            step_stats.append({
                'step_id': step.step_id,
                'step_order': step.step_order,
                'step_title': step.step_title,
                'submissions': submissions,
                'correct': correct,
                'success_rate': round((correct / submissions * 100) if submissions > 0 else 0, 2),
                'avg_score': round(step_avg_score, 2)
            })
        
        return success_response(
            data={
                'experiment': {
                    'experiment_id': experiment.experiment_id,
                    'experiment_name': experiment.experiment_name,
                    'status': experiment.status
                },
                'overview': {
                    'participants': participants,
                    'completed': completed,
                    'in_progress': in_progress,
                    'completion_rate': round((completed / participants * 100) if participants > 0 else 0, 2),
                    'avg_score': round(avg_score, 2),
                    'avg_duration_minutes': round(avg_duration / 60, 2) if avg_duration else 0
                },
                'step_statistics': step_stats
            },
            message="实验统计获取成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"获取实验统计失败: {str(e)}")
        return error_response("获取统计数据失败", code=500)


@bp.route('/student/<int:student_id>', methods=['GET'])
@require_auth(required_role=['teacher', 'admin'])
def get_student_statistics(student_id):
    """
    获取学生的学习统计
    
    包括：参与的实验、完成情况、总分等
    """
    try:
        # 验证学生存在
        student = User.query.filter_by(
            user_id=student_id,
            role='student',
            is_deleted=False
        ).first()
        
        if not student:
            return error_response("学生不存在", code=404)
        
        # 参与的实验数
        participated = UserProgress.query.filter_by(
            user_id=student_id
        ).count()
        
        # 完成的实验数
        completed = UserProgress.query.filter_by(
            user_id=student_id,
            status='completed'
        ).count()
        
        # 总提交次数
        total_submissions = UserSubmission.query.filter_by(
            user_id=student_id,
            is_deleted=False
        ).count()
        
        # 正确提交次数
        correct_submissions = UserSubmission.query.filter_by(
            user_id=student_id,
            is_correct=True,
            is_deleted=False
        ).count()
        
        # 总分
        total_score = db.session.query(
            func.sum(UserProgress.total_score)
        ).filter_by(
            user_id=student_id
        ).scalar() or 0
        
        # 平均分
        avg_score = db.session.query(
            func.avg(UserProgress.total_score)
        ).filter_by(
            user_id=student_id
        ).scalar() or 0
        
        # 最近的实验进度
        recent_progress = UserProgress.query.filter_by(
            user_id=student_id
        ).order_by(
            UserProgress.last_active_at.desc()
        ).limit(5).all()
        
        progress_list = []
        for progress in recent_progress:
            experiment = Experiment.query.get(progress.experiment_id)
            if experiment:
                progress_list.append({
                    'experiment_id': experiment.experiment_id,
                    'experiment_name': experiment.experiment_name,
                    'status': progress.status,
                    'completed_steps': progress.completed_steps,
                    'total_steps': progress.total_steps,
                    'total_score': progress.total_score,
                    'last_active_at': progress.last_active_at.isoformat() if progress.last_active_at else None
                })
        
        return success_response(
            data={
                'student': {
                    'user_id': student.user_id,
                    'username': student.username,
                    'real_name': student.real_name
                },
                'overview': {
                    'participated_experiments': participated,
                    'completed_experiments': completed,
                    'completion_rate': round((completed / participated * 100) if participated > 0 else 0, 2),
                    'total_submissions': total_submissions,
                    'correct_submissions': correct_submissions,
                    'success_rate': round((correct_submissions / total_submissions * 100) if total_submissions > 0 else 0, 2),
                    'total_score': int(total_score),
                    'avg_score': round(avg_score, 2)
                },
                'recent_progress': progress_list
            },
            message="学生统计获取成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"获取学生统计失败: {str(e)}")
        return error_response("获取统计数据失败", code=500)


@bp.route('/leaderboard', methods=['GET'])
@require_auth()
def get_leaderboard():
    """
    获取排行榜
    
    可按实验ID筛选，或查看全局排行
    """
    try:
        experiment_id = request.args.get('experiment_id', type=int)
        limit = request.args.get('limit', 10, type=int)
        
        if limit > 100:
            limit = 100
        
        if experiment_id:
            # 特定实验排行榜
            rankings = db.session.query(
                User.user_id,
                User.username,
                User.real_name,
                UserProgress.total_score,
                UserProgress.completed_steps,
                UserProgress.total_steps,
                UserProgress.completed_at
            ).join(
                UserProgress,
                User.user_id == UserProgress.user_id
            ).filter(
                UserProgress.experiment_id == experiment_id,
                User.is_deleted == False
            ).order_by(
                desc(UserProgress.total_score),
                UserProgress.completed_at
            ).limit(limit).all()
            
        else:
            # 全局排行榜（按总分）
            rankings = db.session.query(
                User.user_id,
                User.username,
                User.real_name,
                func.sum(UserProgress.total_score).label('total_score'),
                func.count(UserProgress.progress_id).label('completed_experiments')
            ).join(
                UserProgress,
                User.user_id == UserProgress.user_id
            ).filter(
                User.is_deleted == False,
                UserProgress.status == 'completed'
            ).group_by(
                User.user_id
            ).order_by(
                desc('total_score')
            ).limit(limit).all()
        
        leaderboard = []
        for rank, row in enumerate(rankings, 1):
            if experiment_id:
                leaderboard.append({
                    'rank': rank,
                    'user_id': row.user_id,
                    'username': row.username,
                    'real_name': row.real_name,
                    'score': row.total_score,
                    'completed_steps': row.completed_steps,
                    'total_steps': row.total_steps,
                    'completed_at': row.completed_at.isoformat() if row.completed_at else None
                })
            else:
                leaderboard.append({
                    'rank': rank,
                    'user_id': row.user_id,
                    'username': row.username,
                    'real_name': row.real_name,
                    'total_score': int(row.total_score) if row.total_score else 0,
                    'completed_experiments': row.completed_experiments
                })
        
        return success_response(
            data={
                'leaderboard': leaderboard,
                'experiment_id': experiment_id
            },
            message="排行榜获取成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"获取排行榜失败: {str(e)}")
        return error_response("获取排行榜失败", code=500)


def _get_active_students_count(since_time):
    """获取活跃学生数（私有辅助函数）"""
    return db.session.query(
        func.count(func.distinct(UserSubmission.user_id))
    ).filter(
        UserSubmission.submitted_at >= since_time,
        UserSubmission.is_deleted == False
    ).scalar() or 0
