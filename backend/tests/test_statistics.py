#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计API测试用例 - 修复版
"""

import pytest
import json
from app import create_app
from app.extensions import db
from app.models import User, Experiment, ExperimentStep, UserProgress, UserSubmission, Organization


class TestStatisticsAPI:
    """统计API测试"""

    @pytest.fixture(scope='function')
    def app(self):
        """创建测试应用"""
        app = create_app('testing')

        with app.app_context():
            db.create_all()

            # 创建测试组织
            org = Organization(
                org_name='测试组织',
                org_code='test_org',
                org_type='school',
                status='active'
            )
            db.session.add(org)
            db.session.commit()

            yield app

            db.session.remove()
            db.drop_all()

    @pytest.fixture(scope='function')
    def client(self, app):
        """测试客户端"""
        return app.test_client()

    @pytest.fixture(scope='function')
    def admin_user(self, app):
        """创建管理员用户"""
        with app.app_context():
            org = Organization.query.filter_by(org_code='test_org').first()
            admin = User(
                username='test_admin',
                real_name='测试管理员',
                role='admin',
                org_id=org.org_id,
                status='active'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            return admin

    @pytest.fixture(scope='function')
    def admin_token(self, client, admin_user):
        """获取管理员Token"""
        response = client.post('/api/v1/auth/login', json={
            'username': 'test_admin',
            'password': 'admin123'
        })
        data = json.loads(response.data)
        return data['data']['token']

    def test_get_overview_success(self, client, admin_token):
        """测试获取系统概览 - 成功"""
        response = client.get(
            '/api/v1/statistics/overview',
            headers={'Authorization': f'Bearer {admin_token}'}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'experiments' in data['data']
        assert 'students' in data['data']
        assert 'submissions' in data['data']

        # 验证数据结构
        assert 'total' in data['data']['experiments']
        assert 'active' in data['data']['experiments']
        print(f"✅ 系统概览测试通过: {data['data']}")

    def test_get_overview_unauthorized(self, client):
        """测试未授权访问 - 应该失败"""
        response = client.get('/api/v1/statistics/overview')
        assert response.status_code == 401
        print("✅ 未授权访问测试通过")

    def test_get_leaderboard(self, client, admin_token):
        """测试排行榜"""
        response = client.get(
            '/api/v1/statistics/leaderboard?limit=10',
            headers={'Authorization': f'Bearer {admin_token}'}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'leaderboard' in data['data']
        assert isinstance(data['data']['leaderboard'], list)
        print(f"✅ 排行榜测试通过: 返回 {len(data['data']['leaderboard'])} 条记录")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])