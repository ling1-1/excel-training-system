#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask扩展初始化
"""

from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import redis

# 初始化扩展
db = SQLAlchemy()
cors = CORS()

# Redis连接
redis_client = None


def init_extensions(app):
    """初始化所有扩展"""
    
    # 初始化数据库
    db.init_app(app)
    
    # 初始化CORS
    cors.init_app(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 初始化Redis
    global redis_client
    redis_client = redis.from_url(
        app.config['REDIS_URL'],
        decode_responses=True
    )
    
    return app
