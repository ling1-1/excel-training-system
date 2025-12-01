#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API v1初始化
"""

from flask import Blueprint

# 创建API v1蓝图
api_v1 = Blueprint('api_v1', __name__)


def init_api(app):
    """初始化所有API蓝图"""
    from app.api.v1 import auth, student, teacher, file, prompt, statistics
    
    # 注册蓝图
    app.register_blueprint(auth.bp)
    app.register_blueprint(student.bp)
    app.register_blueprint(teacher.bp)
    app.register_blueprint(file.bp)
    app.register_blueprint(prompt.bp)
    app.register_blueprint(statistics.bp)
