#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API测试示例
"""

import json
import pytest


class TestAuthAPI:
    """认证API测试"""
    
    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
    
    def test_login_success(self, client, session):
        """测试登录成功"""
        from app.models import User
        
        # 创建测试用户
        user = User(username='testuser', role='student', status='active')
        user.set_password('test123')
        session.add(user)
        session.commit()
        
        # 登录
        response = client.post('/api/v1/auth/login', json={
            'username': 'testuser',
            'password': 'test123'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'token' in data['data']
    
    def test_login_fail(self, client):
        """测试登录失败"""
        response = client.post('/api/v1/auth/login', json={
            'username': 'wronguser',
            'password': 'wrongpass'
        })
        
        assert response.status_code == 401


class TestStudentAPI:
    """学生端API测试"""
    
    def test_get_experiments(self, client, auth_headers, session):
        """测试获取实验列表"""
        from app.models import Experiment, User
        
        # 创建教师用户
        teacher = User(username='teacher', role='teacher', status='active')
        session.add(teacher)
        session.flush()
        
        # 创建已发布的实验
        exp = Experiment(
            experiment_name='测试实验',
            description='测试描述',
            status='active',
            created_by=teacher.user_id
        )
        session.add(exp)
        session.commit()
        
        # 获取列表
        response = client.get(
            '/api/v1/student/experiments',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert len(data['data']['items']) > 0
    
    def test_submit_work_missing_params(self, client, auth_headers):
        """测试提交作业缺少参数"""
        response = client.post(
            '/api/v1/student/submissions',
            headers=auth_headers,
            json={'experiment_id': 1}  # 缺少step_id和image_url
        )
        
        assert response.status_code == 422


class TestTeacherAPI:
    """教师端API测试"""
    
    def test_create_experiment(self, client, admin_headers):
        """测试创建实验"""
        response = client.post(
            '/api/v1/teacher/experiments',
            headers=admin_headers,
            json={
                'experiment_name': '新实验',
                'description': '实验描述',
                'difficulty': '初级',
                'objectives': ['目标1', '目标2']
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['status'] == 'draft'  # 默认草稿状态
    
    def test_publish_experiment_no_steps(self, client, admin_headers, session):
        """测试发布没有步骤的实验"""
        from app.models import Experiment, User
        
        # 创建管理员
        admin = User(username='admin', role='admin', status='active')
        session.add(admin)
        session.flush()
        
        # 创建实验
        exp = Experiment(
            experiment_name='测试实验',
            status='draft',
            created_by=admin.user_id
        )
        session.add(exp)
        session.commit()
        
        # 尝试发布
        response = client.post(
            f'/api/v1/teacher/experiments/{exp.experiment_id}/publish',
            headers=admin_headers
        )
        
        assert response.status_code == 400  # 应该失败


class TestFileAPI:
    """文件API测试"""
    
    def test_upload_missing_file(self, client, auth_headers):
        """测试上传缺少文件"""
        response = client.post(
            '/api/v1/files/upload',
            headers=auth_headers
        )
        
        assert response.status_code == 400


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
