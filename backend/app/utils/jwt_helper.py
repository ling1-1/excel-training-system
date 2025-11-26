#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JWT认证工具
"""

import jwt
import requests
from functools import wraps
from flask import request, current_app, g
from app.utils.exceptions import AuthenticationError, AuthorizationError


class JWTHelper:
    """JWT辅助类"""
    
    @staticmethod
    def get_public_key():
        """从TeacherOnHand获取公钥"""
        try:
            url = current_app.config['JWT_PUBLIC_KEY_URL']
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            # 假设返回的是JWKS格式，这里简化处理
            # 实际项目中需要根据TeacherOnHand的实际格式解析
            return response.json()
        except Exception as e:
            raise AuthenticationError(f"获取公钥失败: {str(e)}")
    
    @staticmethod
    def decode_token(token):
        """解码JWT token"""
        try:
            # 注意：实际项目中需要使用从TeacherOnHand获取的公钥
            # 这里为了演示使用SECRET_KEY，实际应该使用RS256和公钥
            algorithm = current_app.config.get('JWT_ALGORITHM', 'HS256')
            
            if algorithm == 'RS256':
                # 使用公钥验证（生产环境）
                # public_key = JWTHelper.get_public_key()
                # payload = jwt.decode(token, public_key, algorithms=[algorithm])
                # 暂时使用HS256演示
                payload = jwt.decode(
                    token,
                    current_app.config['JWT_SECRET_KEY'],
                    algorithms=['HS256']
                )
            else:
                # 开发环境使用HS256
                payload = jwt.decode(
                    token,
                    current_app.config['JWT_SECRET_KEY'],
                    algorithms=[algorithm]
                )
            
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token已过期")
        except jwt.InvalidTokenError as e:
            raise AuthenticationError(f"无效的Token: {str(e)}")
    
    @staticmethod
    def get_current_user():
        """获取当前用户"""
        token = JWTHelper.get_token_from_header()
        if not token:
            raise AuthenticationError("缺少认证Token")
        
        payload = JWTHelper.decode_token(token)
        
        # 从payload中提取用户信息
        user_info = {
            'user_id': payload.get('user_id'),
            'username': payload.get('username'),
            'role': payload.get('role', 'student'),
            'external_user_id': payload.get('external_user_id')
        }
        
        if not user_info['user_id']:
            raise AuthenticationError("Token中缺少用户信息")
        
        return user_info
    
    @staticmethod
    def get_token_from_header():
        """从请求头获取Token"""
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            raise AuthenticationError("无效的Authorization头格式")
        
        return parts[1]
    
    @staticmethod
    def create_token(user_id, username, role, external_user_id=None):
        """创建JWT token（用于测试）"""
        import datetime
        
        payload = {
            'user_id': user_id,
            'username': username,
            'role': role,
            'external_user_id': external_user_id,
            'exp': datetime.datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
        }
        
        return jwt.encode(
            payload,
            current_app.config['JWT_SECRET_KEY'],
            algorithm='HS256'
        )


def require_auth(required_role=None):
    """认证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # 获取当前用户
                user_info = JWTHelper.get_current_user()
                g.current_user = user_info
                
                # 检查角色权限
                if required_role:
                    if isinstance(required_role, str):
                        required_roles = [required_role]
                    else:
                        required_roles = required_role
                    
                    if user_info['role'] not in required_roles:
                        raise AuthorizationError(
                            f"需要{'/'.join(required_roles)}角色权限"
                        )
                
                return f(*args, **kwargs)
            
            except (AuthenticationError, AuthorizationError) as e:
                from app.utils.response import error_response
                return error_response(str(e), e.code)
        
        return decorated_function
    return decorator
