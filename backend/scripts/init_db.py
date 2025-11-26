#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
"""

import os
import sys

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models import User, AIPromptTemplate, SystemConfig
from werkzeug.security import generate_password_hash


def init_database():
    """初始化数据库"""
    
    app = create_app('development')
    
    with app.app_context():
        # 创建所有表
        print("创建数据库表...")
        db.create_all()
        print("✓ 数据库表创建成功")
        
        # 创建默认管理员
        create_default_admin()
        
        # 创建默认AI提示词模板
        create_default_prompts()
        
        # 创建系统配置
        create_system_config()
        
        print("\n✓ 数据库初始化完成！")


def create_default_admin():
    """创建默认管理员"""
    
    admin = User.query.filter_by(username='admin').first()
    
    if not admin:
        print("\n创建默认管理员...")
        admin = User(
            username='admin',
            real_name='系统管理员',
            email='admin@example.com',
            role='admin',
            status='active'
        )
        admin.set_password('admin123')  # 默认密码
        
        db.session.add(admin)
        db.session.commit()
        
        print("✓ 管理员创建成功")
        print("  用户名: admin")
        print("  密码: admin123")
        print("  ⚠️  请及时修改密码！")
    else:
        print("\n管理员已存在，跳过创建")


def create_default_prompts():
    """创建默认AI提示词模板"""
    
    existing = AIPromptTemplate.query.filter_by(template_code='excel_general').first()
    
    if not existing:
        print("\n创建默认AI提示词模板...")
        
        template = AIPromptTemplate(
            template_name='通用Excel操作批改模板',
            template_code='excel_general',
            template_category='general',
            prompt_content='''你是一位专业的Excel操作评估专家。请根据以下信息对学生的Excel操作进行批改：

操作类型: {step_type}
操作要求: {requirements}
预期结果: {expected_result}

请对比两张图片：
1. 第一张是标准答案图片
2. 第二张是学生提交的图片

请严格按照以下JSON格式返回评估结果：

```json
{{
  "is_correct": true/false/null,
  "confidence": 0.95,
  "score": 100,
  "verification_points": [
    "具体的验证点1",
    "具体的验证点2"
  ],
  "error_type": "错误类型（如有）",
  "error_details": "错误详情（如有）",
  "suggestions": [
    "改进建议1",
    "改进建议2"
  ]
}}
```

评分标准：
- 完全正确: 100分
- 基本正确但有小问题: 70-90分
- 有明显错误: 30-60分
- 完全错误: 0-20分

注意：
1. is_correct: 如果无法准确判断，请返回null
2. confidence: 表示你的判断置信度（0.0-1.0）
3. verification_points: 根据实际对比情况动态生成，不要使用固定的几条
4. 只返回JSON，不要有其他文字''',
            system_prompt='你是一位严谨、专业的Excel教学评估专家，具备丰富的Excel操作经验。',
            variables=['step_type', 'step_title', 'requirements', 'expected_result'],
            expected_format={
                'is_correct': 'boolean or null',
                'confidence': 'float (0.0-1.0)',
                'score': 'int (0-100)',
                'verification_points': 'array of strings',
                'error_type': 'string',
                'error_details': 'string',
                'suggestions': 'array of strings'
            },
            version='1.0',
            is_default=True,
            status='active'
        )
        
        db.session.add(template)
        db.session.commit()
        
        print("✓ 默认提示词模板创建成功")
    else:
        print("\n默认提示词模板已存在，跳过创建")


def create_system_config():
    """创建系统配置"""
    
    configs = [
        {
            'config_key': 'system_name',
            'config_value': 'Excel实训智能批改系统',
            'config_type': 'string',
            'config_description': '系统名称',
            'is_public': True
        },
        {
            'config_key': 'version',
            'config_value': '1.0.0',
            'config_type': 'string',
            'config_description': '系统版本',
            'is_public': True
        },
        {
            'config_key': 'maintenance_mode',
            'config_value': 'false',
            'config_type': 'boolean',
            'config_description': '维护模式',
            'is_public': False
        }
    ]
    
    print("\n创建系统配置...")
    count = 0
    
    for cfg in configs:
        existing = SystemConfig.query.get(cfg['config_key'])
        if not existing:
            config = SystemConfig(**cfg)
            db.session.add(config)
            count += 1
    
    if count > 0:
        db.session.commit()
        print(f"✓ 创建了 {count} 个系统配置")
    else:
        print("系统配置已存在，跳过创建")


if __name__ == '__main__':
    try:
        init_database()
    except Exception as e:
        print(f"\n❌ 初始化失败: {str(e)}")
        sys.exit(1)
