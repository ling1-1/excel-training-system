#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用启动文件
"""

import os
from app import create_app

# 创建应用实例
app = create_app(os.getenv('FLASK_ENV', 'development'))

if __name__ == '__main__':
    # 开发服务器
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG']
    )
