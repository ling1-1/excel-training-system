#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask应用工厂
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify
from app.config import config
from app.extensions import init_extensions
from app.api.v1 import init_api
from app.utils import AppException


def create_app(config_name=None):
    """创建Flask应用"""

    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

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
