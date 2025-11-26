# backend/app/__init__.py
def create_app(env='development'):
    # 应用初始化逻辑（如Flask app创建、配置加载等）
    from flask import Flask
    app = Flask(__name__)
    # 配置加载等代码
    return app