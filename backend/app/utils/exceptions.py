#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自定义异常类
"""


class AppException(Exception):
    """应用基础异常"""
    def __init__(self, message, code=400):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuthenticationError(AppException):
    """认证异常"""
    def __init__(self, message="认证失败"):
        super().__init__(message, code=401)


class AuthorizationError(AppException):
    """授权异常"""
    def __init__(self, message="权限不足"):
        super().__init__(message, code=403)


class ResourceNotFoundError(AppException):
    """资源不存在异常"""
    def __init__(self, message="资源不存在"):
        super().__init__(message, code=404)


class ValidationError(AppException):
    """数据验证异常"""
    def __init__(self, message="数据验证失败", errors=None):
        super().__init__(message, code=422)
        self.errors = errors


class FileUploadError(AppException):
    """文件上传异常"""
    def __init__(self, message="文件上传失败"):
        super().__init__(message, code=400)


class PublishError(AppException):
    """发布异常"""
    def __init__(self, message="发布失败"):
        super().__init__(message, code=400)


class AIServiceError(AppException):
    """AI服务异常"""
    def __init__(self, message="AI服务异常"):
        super().__init__(message, code=500)
