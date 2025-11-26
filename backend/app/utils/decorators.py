#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
装饰器工具
"""

from functools import wraps
from flask import g
from app.utils.exceptions import AuthorizationError


def require_roles(*roles):
    """要求特定角色"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(g, 'current_user'):
                raise AuthorizationError("未登录")
            
            user_role = g.current_user.get('role')
            if user_role not in roles:
                raise AuthorizationError(f"需要{'/'.join(roles)}角色权限")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def validate_request(*required_fields):
    """验证请求参数"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request
            from app.utils.exceptions import ValidationError
            
            data = request.get_json() if request.is_json else request.form
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                raise ValidationError(
                    f"缺少必需参数: {', '.join(missing_fields)}",
                    errors={'missing_fields': missing_fields}
                )
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
