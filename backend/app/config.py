#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用配置文件
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    """基础配置"""
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:root@localhost:3306/excel_training'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_POOL_RECYCLE = 3600
    SQLALCHEMY_POOL_TIMEOUT = 30
    SQLALCHEMY_ECHO = False
    
    # Redis配置
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', SECRET_KEY)
    JWT_ALGORITHM = 'RS256'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_PUBLIC_KEY_URL = os.getenv(
        'JWT_PUBLIC_KEY_URL',
        'https://teacheronhand.com/.well-known/jwks.json'
    )
    
    # 火山引擎TOS配置
    TOS_ACCESS_KEY = os.getenv('VOLC_ACCESSKEY')
    TOS_SECRET_KEY = os.getenv('VOLC_SECRETKEY')
    TOS_ENDPOINT = os.getenv('TOS_ENDPOINT', 'tos-cn-beijing.volces.com')
    TOS_REGION = os.getenv('TOS_REGION', 'cn-beijing')
    TOS_BUCKET = os.getenv('TOS_BUCKET', 'excel-training')
    TOS_URL_EXPIRE_DAYS = int(os.getenv('TOS_URL_EXPIRE_DAYS', '7'))
    
    # 火山引擎AI配置
    ARK_API_KEY = os.getenv('ARK_API_KEY')
    ARK_MODEL_ENDPOINT = os.getenv('ARK_MODEL_ENDPOINT', 'ep-20250725094825-n4mmk')
    AI_BASE_URL = os.getenv('AI_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3')
    
    # 文件大小限制
    MAX_IMAGE_SIZE = 5 * 1024 * 1024   # 5MB
    MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50MB
    MAX_DATA_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # AI批改配置
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', '0.6'))
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_DIR = 'logs'
    LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # CORS配置
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """测试环境配置"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
