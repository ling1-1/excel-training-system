#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试配置和基类
"""

import pytest
import os
import sys  # 新增：导入sys模块

# 新增：将backend目录（app的父目录）添加到sys.path
# 路径说明：conftest.py位于backend/tests目录，需向上跳转1级到backend目录
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
print("当前sys.path:", sys.path)  # 查看是否包含backend目录
# 设置测试环境变量
os.environ['FLASK_ENV'] = 'testing'

# conftest.py 中新增Redis模拟夹具
from unittest.mock import Mock, patch
import pytest

@pytest.fixture(scope='session', autouse=True)
def mock_redis(app):
    """模拟Redis客户端，替代实际连接"""
    with patch('app.extensions.redis_client') as mock_client:
        # 模拟ping()方法返回True，避免健康检查失败
        mock_client.ping.return_value = True
        # 模拟其他必要方法（如get、set）
        mock_client.get.return_value = '{"key": "value"}'
        yield mock_client

@pytest.fixture(scope='session')
def app():
    """创建测试应用"""
    from app import create_app
    
    app = create_app('testing')
    
    # 创建应用上下文
    ctx = app.app_context()
    ctx.push()
    
    yield app
    
    ctx.pop()


@pytest.fixture(scope='session')
def _db(app):
    """创建测试数据库"""
    from app.extensions import db
    # ⭐ 先删除所有表（关键！）
    db.drop_all()
    # 创建所有表
    db.create_all()
    
    yield db
    
    # 清理
    db.session.remove()
    db.drop_all()


@pytest.fixture(scope='function')
def session(_db):
    """创建数据库会话 - 每个测试函数独立的会话"""
    # 开始事务
    _db.session.begin_nested()
    
    yield _db.session
    
    # 回滚事务
    _db.session.rollback()


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def auth_headers(app, _db):
    """创建学生认证头"""
    from app.models import User
    from app.utils import JWTHelper
    from app.extensions import db
    
    # 检查用户是否已存在
    user = User.query.filter_by(username='testuser').first()
    if not user:
        user = User(
            username='testuser',
            role='student',
            status='active'
        )
        user.set_password('test123')
        db.session.add(user)
        db.session.commit()
    
    # 生成token
    token = JWTHelper.create_token(
        user_id=user.user_id,
        username=user.username,
        role=user.role
    )
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def teacher_headers(app, _db):
    """创建教师认证头"""
    from app.models import User
    from app.utils import JWTHelper
    from app.extensions import db
    
    user = User.query.filter_by(username='testteacher').first()
    if not user:
        user = User(
            username='testteacher',
            role='teacher',
            status='active'
        )
        user.set_password('teacher123')
        db.session.add(user)
        db.session.commit()
    
    token = JWTHelper.create_token(
        user_id=user.user_id,
        username=user.username,
        role=user.role
    )
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def admin_headers(app, _db):
    """创建管理员认证头"""
    from app.models import User
    from app.utils import JWTHelper
    from app.extensions import db
    
    admin = User.query.filter_by(username='testadmin').first()
    if not admin:
        admin = User(
            username='testadmin',
            role='admin',
            status='active'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
    
    token = JWTHelper.create_token(
        user_id=admin.user_id,
        username=admin.username,
        role=admin.role
    )
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def sample_experiment(app, _db, admin_headers):
    """创建示例实验"""
    from app.models import Experiment
    from app.extensions import db
    
    exp = Experiment(
        experiment_name='测试实验',
        difficulty='初级',
        description='测试用实验',
        status='draft',
        created_by=1
    )
    db.session.add(exp)
    db.session.commit()
    
    yield exp
