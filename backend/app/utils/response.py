#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一响应工具
"""

from flask import jsonify
from datetime import datetime


def success_response(data=None, message="操作成功", code=200):
    """成功响应"""
    return jsonify({
        'success': True,
        'code': code,
        'message': message,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }), code


def error_response(message="操作失败", code=400, errors=None):
    """错误响应"""
    response = {
        'success': False,
        'code': code,
        'message': message,
        'timestamp': datetime.now().isoformat()
    }
    if errors:
        response['errors'] = errors
    return jsonify(response), code


def paginated_response(items, total, page, page_size, message="查询成功"):
    """分页响应"""
    return success_response(
        data={
            'items': items,
            'pagination': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            }
        },
        message=message
    )
