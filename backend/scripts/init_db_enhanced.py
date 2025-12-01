#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本 - 增强版
支持：创建表、插入默认数据、重置数据库
"""

import os
import sys
import argparse

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models import (
    User, Organization, Experiment, ExperimentStep,
    ExperimentObjective, ExperimentStepImage,
    UserSubmission, UserProgress,
    AIPromptTemplate, SystemConfig
)


def create_tables():
    """创建所有数据表"""
    print("\n" + "=" * 60)
    print("📋 创建数据库表...")
    print("=" * 60)
    
    db.create_all()
    
    # 验证表是否创建成功
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    
    print(f"\n✅ 成功创建 {len(tables)} 个数据表:")
    for table in sorted(tables):
        print(f"  - {table}")
    
    return True


def create_default_organization():
    """创建默认组织"""
    print("\n" + "=" * 60)
    print("🏢 创建默认组织...")
    print("=" * 60)
    
    default_org = Organization.query.filter_by(org_code='default').first()
    
    if not default_org:
        default_org = Organization(
            org_name='默认组织',
            org_code='default',
            org_type='school',
            contact_name='系统管理员',
            status='active'
        )
        db.session.add(default_org)
        db.session.commit()
        print(f"✅ 默认组织创建成功 (org_id={default_org.org_id})")
    else:
        print(f"ℹ️  默认组织已存在 (org_id={default_org.org_id})")
    
    return default_org


def create_default_admin(org_id):
    """创建默认管理员"""
    print("\n" + "=" * 60)
    print("👤 创建管理员账户...")
    print("=" * 60)
    
    admin = User.query.filter_by(username='admin').first()
    
    if not admin:
        admin = User(
            username='admin',
            real_name='系统管理员',
            email='admin@example.com',
            role='admin',
            org_id=org_id,
            status='active'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        
        print("✅ 管理员账户创建成功")
        print(f"   用户名: admin")
        print(f"   密码: admin123")
        print(f"   ⚠️  请立即修改默认密码！")
    else:
        print(f"ℹ️  管理员账户已存在 (user_id={admin.user_id})")
    
    return admin


def create_demo_users(org_id):
    """创建演示用户（可选）"""
    print("\n" + "=" * 60)
    print("👥 创建演示用户...")
    print("=" * 60)
    
    demo_users = [
        {
            'username': 'teacher1',
            'real_name': '张老师',
            'email': 'teacher1@example.com',
            'role': 'teacher',
            'password': 'teacher123'
        },
        {
            'username': 'student1',
            'real_name': '李同学',
            'email': 'student1@example.com',
            'role': 'student',
            'password': 'student123'
        }
    ]
    
    created_count = 0
    for user_data in demo_users:
        existing = User.query.filter_by(username=user_data['username']).first()
        if not existing:
            user = User(
                username=user_data['username'],
                real_name=user_data['real_name'],
                email=user_data['email'],
                role=user_data['role'],
                org_id=org_id,
                status='active'
            )
            user.set_password(user_data['password'])
            db.session.add(user)
            created_count += 1
    
    if created_count > 0:
        db.session.commit()
        print(f"✅ 创建了 {created_count} 个演示用户")
        print("   teacher1/teacher123 (教师)")
        print("   student1/student123 (学生)")
    else:
        print("ℹ️  演示用户已存在")


def create_default_prompts(admin_id):
    """创建默认AI提示词模板"""
    print("\n" + "=" * 60)
    print("🤖 创建AI提示词模板...")
    print("=" * 60)
    
    existing = AIPromptTemplate.query.filter_by(template_code='excel_general').first()
    
    if not existing:
        template = AIPromptTemplate(
            template_name='通用Excel操作批改模板',
            template_code='excel_general',
            template_category='general',
            prompt_content='''你是Excel操作评估专家。现在要批改学生的Excel操作是否正确。

【任务信息】
步骤类型：{step_type}
步骤标题：{step_title}

【操作要求】
{requirements}

【预期结果】
{expected_result}

【你的任务】
我会给你看两张图片：
1. 第一张图是"学生提交的截图"
2. 第二张图是"标准答案截图"

请仔细对比这两张图片，判断学生的操作是否正确。

【评估要点】
1. 界面元素：学生是否打开了正确的对话框/菜单
2. 参数设置：对话框中的参数、字段选择是否正确
3. 数据结果：最终显示的数据是否符合要求
4. 整体一致性：学生截图与标准答案是否基本一致

【判断标准】
- 如果学生操作与标准答案完全一致或基本一致（允许细微差异如窗口位置），判定为"正确"
- 如果存在明显错误（参数错误、数据不对、操作步骤遗漏），判定为"错误"
- 如果图片模糊、不完整或无法判断，返回"无法确定"

【返回格式】⚠️ 非常重要
请严格按照以下JSON格式返回，不要添加任何其他文字：

{
    "is_correct": true,
    "confidence": 0.95,
    "score": 100,
    "verification_points": [
        "验证点说明（根据实际情况动态生成，使用✓表示正确，✗表示错误）"
    ],
    "error_type": "错误类型（正确时为空）",
    "error_details": "详细说明哪里错了（正确时为空）",
    "suggestions": ["给学生的改进建议（可选）"]
}

【字段说明】
- is_correct: true(正确) / false(错误) / null(无法确定)
- confidence: 判断的置信度，0.0-1.0，越接近1越确定
- score: 得分，正确100分，错误0-80分（部分正确给相应分数）
- verification_points: 验证点列表，根据实际对比情况动态生成
- error_type: 错误类型（正确时为空字符串）
- error_details: 详细说明（正确时为空字符串）
- suggestions: 改进建议数组（可以为空数组）

现在请开始评估。''',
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
            status='active',
            created_by=admin_id
        )
        
        db.session.add(template)
        db.session.commit()
        
        print(f"✅ 默认提示词模板创建成功 (template_id={template.template_id})")
    else:
        print(f"ℹ️  默认提示词模板已存在 (template_id={existing.template_id})")


def create_system_config():
    """创建系统配置"""
    print("\n" + "=" * 60)
    print("⚙️  创建系统配置...")
    print("=" * 60)
    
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
        },
        {
            'config_key': 'max_image_size',
            'config_value': '5242880',
            'config_type': 'int',
            'config_description': '最大图片大小（5MB）',
            'is_public': True
        },
        {
            'config_key': 'max_video_size',
            'config_value': '52428800',
            'config_type': 'int',
            'config_description': '最大视频大小（50MB）',
            'is_public': True
        },
        {
            'config_key': 'confidence_threshold',
            'config_value': '0.6',
            'config_type': 'string',
            'config_description': 'AI判断置信度阈值',
            'is_public': False
        }
    ]
    
    created_count = 0
    for cfg in configs:
        existing = SystemConfig.query.get(cfg['config_key'])
        if not existing:
            config = SystemConfig(**cfg)
            db.session.add(config)
            created_count += 1
    
    if created_count > 0:
        db.session.commit()
        print(f"✅ 创建了 {created_count} 个系统配置")
    else:
        print("ℹ️  系统配置已存在")


def init_database(include_demo=False):
    """完整初始化数据库"""
    print("\n" + "=" * 80)
    print("🚀 Excel实训系统 - 数据库初始化")
    print("=" * 80)
    
    app = create_app('development')
    
    with app.app_context():
        # 1. 创建表
        create_tables()
        
        # 2. 创建默认组织
        default_org = create_default_organization()
        
        # 3. 创建管理员
        admin = create_default_admin(default_org.org_id)
        
        # 4. 创建演示用户（可选）
        if include_demo:
            create_demo_users(default_org.org_id)
        
        # 5. 创建AI提示词模板
        create_default_prompts(admin.user_id)
        
        # 6. 创建系统配置
        create_system_config()
        
        print("\n" + "=" * 80)
        print("🎉 数据库初始化完成！")
        print("=" * 80)
        print("\n📋 快速开始：")
        print("  1. 使用 admin/admin123 登录系统")
        print("  2. 修改管理员密码")
        print("  3. 配置火山引擎TOS和ARK参数")
        print("  4. 创建教师和学生账户")
        print("  5. 开始创建实验\n")


def drop_all_tables():
    """删除所有表"""
    print("\n" + "=" * 80)
    print("⚠️  警告：删除所有数据表")
    print("=" * 80)
    
    app = create_app('development')
    
    with app.app_context():
        confirm = input("\n此操作将删除所有数据，是否继续？(输入 yes 确认): ")
        if confirm.lower() == 'yes':
            print("\n正在删除所有表...")
            db.drop_all()
            print("✅ 所有表已删除")
        else:
            print("❌ 操作已取消")


def reset_database(include_demo=False):
    """重置数据库（删除后重新初始化）"""
    print("\n" + "=" * 80)
    print("🔄 重置数据库")
    print("=" * 80)
    
    app = create_app('development')
    
    with app.app_context():
        confirm = input("\n此操作将删除并重建所有数据，是否继续？(输入 yes 确认): ")
        if confirm.lower() == 'yes':
            print("\n正在删除现有表...")
            db.drop_all()
            print("✅ 现有表已删除")
            
            # 重新初始化
            init_database(include_demo)
        else:
            print("❌ 操作已取消")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Excel实训系统 - 数据库管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  初始化数据库（不含演示用户）:
    python init_db.py init
  
  初始化数据库（包含演示用户）:
    python init_db.py init --demo
  
  删除所有表:
    python init_db.py drop
  
  重置数据库:
    python init_db.py reset
    python init_db.py reset --demo
        '''
    )
    
    parser.add_argument(
        'action',
        choices=['init', 'drop', 'reset'],
        help='操作类型'
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='是否创建演示用户（teacher1, student1）'
    )
    
    args = parser.parse_args()
    
    try:
        if args.action == 'init':
            init_database(include_demo=args.demo)
        elif args.action == 'drop':
            drop_all_tables()
        elif args.action == 'reset':
            reset_database(include_demo=args.demo)
    except Exception as e:
        print(f"\n❌ 操作失败: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
