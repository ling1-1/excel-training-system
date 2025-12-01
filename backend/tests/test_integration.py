#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试脚本
用于验证新功能是否正确集成
"""
import os
import sys  # 新增：导入sys模块

# 新增：将backend目录（app的父目录）添加到sys.path
# 路径说明：conftest.py位于backend/tests目录，需向上跳转1级到backend目录
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
print("当前sys.path:", sys.path)  # 查看是否包含backend目录

def test_validator_import():
    """测试验证器导入"""
    try:
        from app.utils.validator import Validator, ExperimentValidator
        print("✅ Validator 导入成功")

        # 测试邮箱验证
        assert Validator.validate_email('test@example.com') == True
        assert Validator.validate_email('invalid') == False
        print("✅ Validator 功能正常")

        return True
    except Exception as e:
        print(f"❌ Validator 导入失败: {str(e)}")
        return False


def test_statistics_api():
    """测试统计API蓝图"""
    try:
        from app.api.v1 import statistics
        print("✅ Statistics API 导入成功")

        # 检查蓝图是否有正确的URL前缀
        assert statistics.bp.url_prefix == '/api/v1/statistics'
        print("✅ Statistics API 配置正确")

        return True
    except Exception as e:
        print(f"❌ Statistics API 导入失败: {str(e)}")
        return False


def test_api_registration():
    """测试API蓝图注册"""
    try:
        from app import create_app
        app = create_app('testing')

        # 检查统计API是否注册
        blueprints = [bp.name for bp in app.blueprints.values()]

        if 'statistics' in blueprints:
            print("✅ Statistics API 已注册到应用")
            return True
        else:
            print("❌ Statistics API 未注册")
            print(f"   已注册的蓝图: {blueprints}")
            return False

    except Exception as e:
        print(f"❌ API注册测试失败: {str(e)}")
        return False


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🧪 开始集成测试...")
    print("=" * 60 + "\n")

    results = []

    print("1. 测试 Validator 模块")
    results.append(test_validator_import())
    print()

    print("2. 测试 Statistics API 模块")
    results.append(test_statistics_api())
    print()

    print("3. 测试 API 蓝图注册")
    results.append(test_api_registration())
    print()

    print("=" * 60)
    if all(results):
        print("🎉 所有测试通过！集成成功！")
    else:
        print("⚠️  部分测试失败，请检查上面的错误信息")
    print("=" * 60 + "\n")