#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask应用工厂 - 修复版
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify
from app.config import config
from app.extensions import init_extensions
from app.api.v1 import init_api
from app.utils import AppException
from dotenv import load_dotenv

# ⭐⭐⭐ 修复1: 优化 .env 文件加载 ⭐⭐⭐
basedir = os.path.abspath(os.path.dirname(__file__))

# 尝试多个可能的.env位置
possible_env_paths = [
    os.path.join(os.path.dirname(basedir), '.env'),  # backend/.env
    os.path.join(basedir, '.env'),  # backend/app/.env
    os.path.join(os.path.dirname(os.path.dirname(basedir)), '.env'),  # 项目根目录/.env
]

env_loaded = False
env_file_path = None

for path in possible_env_paths:
    if os.path.exists(path):
        print(f"✅ [ENV] 找到.env文件: {path}")
        load_dotenv(path, override=True)
        env_loaded = True
        env_file_path = path
        break

if not env_loaded:
    print(f"⚠️  [ENV] 未找到.env文件，检查以下位置:")
    for path in possible_env_paths:
        print(f"  ❌ {path}")
    print(f"⚠️  [ENV] 将使用系统环境变量或默认配置")
else:
    print(f"✅ [ENV] .env文件加载成功: {env_file_path}")


def create_app(config_name=None):
    """创建Flask应用"""

    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    print(f"🚀 [APP] 创建Flask应用，环境: {config_name}")

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # ⭐⭐⭐ 修复2: 验证关键配置 ⭐⭐⭐
    print("\n" + "=" * 60)
    print("📋 [CONFIG] 关键配置检查:")
    print("=" * 60)

    critical_configs = {
        'TOS_ACCESS_KEY': app.config.get('TOS_ACCESS_KEY'),
        'TOS_SECRET_KEY': app.config.get('TOS_SECRET_KEY'),
        'TOS_BUCKET': app.config.get('TOS_BUCKET'),
        'TOS_ENDPOINT': app.config.get('TOS_ENDPOINT'),
        'DATABASE_URL': app.config.get('SQLALCHEMY_DATABASE_URI'),
        'REDIS_URL': app.config.get('REDIS_URL'),
    }

    all_ok = True
    for key, value in critical_configs.items():
        if value and value != 'None':
            # 对于密钥类的配置，只显示前4位
            if 'KEY' in key or 'SECRET' in key:
                display_value = f"{str(value)[:4]}...****" if len(str(value)) > 4 else "****"
            else:
                display_value = str(value)
            print(f"  ✅ {key}: {display_value}")
        else:
            print(f"  ❌ {key}: 未设置")
            all_ok = False

    print("=" * 60 + "\n")

    if not all_ok:
        print("⚠️  [WARN] 某些关键配置未设置，部分功能可能无法正常工作")
        print("⚠️  [WARN] 请检查 .env 文件是否正确配置")
        print()

    # 初始化扩展
    init_extensions(app)

    # 初始化API
    init_api(app)

    # 注册错误处理器
    register_error_handlers(app)

    # 配置日志
    configure_logging(app)

    # 注册健康检查
    register_health_check(app)

    print(f"✅ [APP] Flask应用创建成功\n")

    return app


def register_error_handlers(app):
    """注册全局错误处理器"""

    @app.errorhandler(AppException)
    def handle_app_exception(e):
        """处理应用异常"""
        return jsonify({
            'success': False,
            'code': e.code,
            'message': e.message,
            'errors': getattr(e, 'errors', None)
        }), e.code

    @app.errorhandler(404)
    def handle_404(e):
        """处理404错误"""
        return jsonify({
            'success': False,
            'code': 404,
            'message': '请求的资源不存在'
        }), 404

    @app.errorhandler(500)
    def handle_500(e):
        """处理500错误"""
        app.logger.error(f'服务器错误: {str(e)}')
        return jsonify({
            'success': False,
            'code': 500,
            'message': '服务器内部错误'
        }), 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        """处理未捕获的异常"""
        app.logger.error(f'未处理的异常: {str(e)}', exc_info=True)
        return jsonify({
            'success': False,
            'code': 500,
            'message': '服务器发生错误'
        }), 500


def configure_logging(app):
    """配置日志"""

    if not app.debug and not app.testing:
        # 创建日志目录
        log_dir = app.config.get('LOG_DIR', 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # 文件日志
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, 'app.log'),
            maxBytes=app.config.get('LOG_MAX_SIZE', 10 * 1024 * 1024),
            backupCount=app.config.get('LOG_BACKUP_COUNT', 5)
        )

        file_handler.setFormatter(logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
        ))

        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

    # 设置日志级别
    log_level = app.config.get('LOG_LEVEL', 'INFO')
    app.logger.setLevel(getattr(logging, log_level))

    app.logger.info('应用启动')


def register_health_check(app):
    """注册健康检查端点"""

    @app.route('/health', methods=['GET'])
    def health_check():
        """健康检查"""
        return jsonify({
            'status': 'healthy',
            'service': 'excel-training-system',
            'version': '1.0.0'
        }), 200

    @app.route('/api/v1/health', methods=['GET'])
    def api_health_check():
        """API健康检查"""
        from app.extensions import db, redis_client

        checks = {
            'api': 'healthy',
            'database': 'unknown',
            'redis': 'unknown'
        }

        # 检查数据库
        try:
            db.session.execute('SELECT 1')
            checks['database'] = 'healthy'
        except Exception as e:
            checks['database'] = f'unhealthy: {str(e)}'

        # 检查Redis
        try:
            redis_client.ping()
            checks['redis'] = 'healthy'
        except Exception as e:
            checks['redis'] = f'unhealthy: {str(e)}'

        # 判断整体状态
        overall_status = 'healthy' if all(
            v == 'healthy' for v in checks.values()
        ) else 'degraded'

        return jsonify({
            'status': overall_status,
            'checks': checks
        }), 200 if overall_status == 'healthy' else 503