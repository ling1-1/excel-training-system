# Excel实训智能批改系统

## 项目说明

这是一个完整的Excel实训智能批改系统，基于Flask + Vue3 + MySQL + TOS + 火山引擎AI开发。

### 主要功能

1. ✅ 前后端分离架构
2. ✅ 实验发布管理（草稿/发布/归档）
3. ✅ 完全使用TOS URL存储图片
4. ✅ AI提示词可配置（存储在MySQL）
5. ✅ JWT认证（支持TeacherOnHand集成）
6. ✅ 逻辑删除
7. ✅ AI智能批改

## 项目结构

```
excel-training-system/
├── backend/          # 后端Flask应用
│   ├── app/
│   │   ├── models/   # 数据模型
│   │   ├── services/ # 业务服务
│   │   ├── api/      # API路由
│   │   └── utils/    # 工具函数
│   ├── scripts/      # 脚本文件
│   └── requirements.txt
├── frontend/         # 前端Vue应用
└── docker-compose.yml
```

## 快速开始

### 1. 环境要求

- Docker & Docker Compose
- 或者：Python 3.11+, Node.js 18+, MySQL 8.0+, Redis 7.0+

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入实际配置
```

### 3. 启动服务

```bash
# 使用Docker Compose
docker-compose up -d

# 初始化数据库
docker-compose exec backend python scripts/init_db.py
```

### 4. 访问系统

- 前端：http://localhost
- 后端API：http://localhost:5000
- API文档：http://localhost:5000/api/docs

## 开发指南

详见项目中的完整设计文档。

## 许可证

MIT License
