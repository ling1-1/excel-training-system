#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试配置和基类
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture(scope='session')
def app():
    """创建测试应用"""
    app = create_app('testing')
    return app


@pytest.fixture(scope='session')
def _db(app):
    """创建测试数据库"""
    with app.app_context():
        db.create_all()
        yield db
        db.drop_all()


@pytest.fixture(scope='function')
def session(_db):
    """创建数据库会话"""
    connection = _db.engine.connect()
    transaction = connection.begin()
    
    session = _db.create_scoped_session(
        options={"bind": connection, "binds": {}}
    )
    
    _db.session = session
    
    yield session
    
    transaction.rollback()
    connection.close()
    session.remove()


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def auth_headers(app):
    """创建认证头"""
    from app.utils import JWTHelper
    
    with app.app_context():
        # 创建测试用户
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
def admin_headers(app):
    """创建管理员认证头"""
    from app.utils import JWTHelper
    
    with app.app_context():
        # 创建管理员用户
        admin = User(
            username='admin',
            role='admin',
            status='active'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        
        # 生成token
        token = JWTHelper.create_token(
            user_id=admin.user_id,
            username=admin.username,
            role=admin.role
        )
        
        return {'Authorization': f'Bearer {token}'}
