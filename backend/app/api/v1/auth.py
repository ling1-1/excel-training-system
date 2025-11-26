#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证API
"""

from flask import Blueprint, request, current_app
from app.extensions import db
from app.models import User
from app.utils import success_response, error_response, JWTHelper
from datetime import datetime

bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')


@bp.route('/login', methods=['POST'])
def login():
    """
    登录（开发测试用）
    
    生产环境应该通过TeacherOnHand回调获取token
    """
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return error_response("缺少用户名或密码", code=400)
        
        # 查找用户
        user = User.query.filter_by(
            username=username,
            is_deleted=False,
            status='active'
        ).first()
        
        if not user or not user.check_password(password):
            return error_response("用户名或密码错误", code=401)
        
        # 创建token
        token = JWTHelper.create_token(
            user_id=user.user_id,
            username=user.username,
            role=user.role,
            external_user_id=user.external_user_id
        )
        
        # 更新最后登录时间
        user.last_login_at = datetime.now()
        db.session.commit()
        
        return success_response(
            data={
                'token': token,
                'user': user.to_dict()
            },
            message="登录成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"登录失败: {str(e)}")
        return error_response("登录失败", code=500)


@bp.route('/callback', methods=['POST'])
def callback():
    """
    TeacherOnHand回调
    
    接收外部系统的JWT token
    """
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return error_response("缺少token", code=400)
        
        # 解析token
        payload = JWTHelper.decode_token(token)
        
        # 查找或创建用户
        external_user_id = payload.get('external_user_id')
        user = User.query.filter_by(
            external_user_id=external_user_id
        ).first()
        
        if not user:
            # 创建新用户
            user = User(
                username=payload.get('username'),
                external_user_id=external_user_id,
                role=payload.get('role', 'student'),
                status='active'
            )
            db.session.add(user)
        
        # 更新最后登录时间
        user.last_login_at = datetime.now()
        db.session.commit()
        
        return success_response(
            data={
                'token': token,
                'user': user.to_dict()
            },
            message="认证成功"
        )
    
    except Exception as e:
        current_app.logger.error(f"回调处理失败: {str(e)}")
        return error_response("认证失败", code=401)


@bp.route('/user', methods=['GET'])
def get_current_user():
    """获取当前用户信息"""
    try:
        user_info = JWTHelper.get_current_user()
        
        # 从数据库获取完整信息
        user = User.query.get(user_info['user_id'])
        if not user:
            return error_response("用户不存在", code=404)
        
        return success_response(
            data=user.to_dict(include_sensitive=False),
            message="查询成功"
        )
    
    except Exception as e:
        return error_response(str(e), code=401)


@bp.route('/refresh', methods=['POST'])
def refresh_token():
    """刷新Token"""
    try:
        user_info = JWTHelper.get_current_user()
        
        # 创建新token
        new_token = JWTHelper.create_token(
            user_id=user_info['user_id'],
            username=user_info['username'],
            role=user_info['role'],
            external_user_id=user_info.get('external_user_id')
        )
        
        return success_response(
            data={'token': new_token},
            message="刷新成功"
        )
    
    except Exception as e:
        return error_response(str(e), code=401)
