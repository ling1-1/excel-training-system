# Excel实训智能批改系统 - 完整系统设计方案

> **版本**: v2.0  
> **更新日期**: 2025年1月21日  
> **目标**: 可直接用于开发的完整技术方案

---

## 📑 目录

1. [项目概述](#项目概述)
2. [核心需求](#核心需求)
3. [系统架构](#系统架构)
4. [数据库设计](#数据库设计)
5. [API接口设计](#api接口设计)
6. [核心功能实现](#核心功能实现)
7. [部署方案](#部署方案)
8. [开发规范](#开发规范)

---

## 1. 项目概述

### 1.1 项目背景

Excel实训智能批改系统是一个基于AI的在线教学平台，用于Excel操作技能的训练和自动批改。

### 1.2 核心价值

- 🤖 **AI智能批改** - 基于火山引擎多模态大模型的图片对比批改
- ⚡ **即时反馈** - 学生提交后秒级获得批改结果
- 📊 **详细分析** - 提供验证点逐项检查和改进建议
- 🎯 **精准定位** - 明确指出错误类型和位置

### 1.3 用户角色

| 角色 | 权限 | 功能 |
|-----|------|------|
| **学生** | 查看已发布实验、提交作业、查看成绩 | 练习实验、获取反馈 |
| **教师** | 创建/编辑/删除实验、查看学生进度 | 管理实验、配置提示词 |
| **管理员** | 所有权限 + 系统配置 | 用户管理、系统配置 |

---

## 2. 核心需求

### 2.1 功能需求总览

```
核心功能
├── 用户认证 (JWT + TeacherOnHand集成)
├── 实验管理
│   ├── 创建实验 (草稿/发布状态)
│   ├── 编辑实验
│   ├── 发布/下架实验 ⭐新增
│   └── 删除实验 (逻辑删除)
├── 步骤管理
│   ├── 添加步骤
│   ├── 上传标准答案图片 (多图支持)
│   ├── 配置文本步骤和视频
│   └── 删除步骤 (逻辑删除)
├── 学生练习
│   ├── 查看已发布实验 ⭐只能看已发布的
│   ├── 分步骤提交截图
│   └── 查看批改结果
├── AI批改
│   ├── 图片对比分析
│   ├── 使用可配置提示词 ⭐新增
│   └── 返回结构化结果
└── 文件存储
    └── 完全使用TOS URL ⭐不使用base64
```

### 2.2 重要业务规则

#### 规则1: 实验发布机制 ⭐

```
状态流转:
draft (草稿) ──[发布]──> active (已发布) ──[下架]──> archived (已归档)
                          │
                          └──[删除]──> is_deleted = 1 (已删除)

规则:
1. 新创建的实验默认状态为 draft
2. 只有 active 状态的实验对学生可见
3. 教师可以随时发布/下架/归档实验
4. 删除操作为逻辑删除，可恢复
5. 发布前必须至少有1个步骤
```

#### 规则2: 图片存储规则 ⭐

```
所有图片处理流程:
1. 前端上传 → 调用文件上传API
2. 后端接收 → 上传到TOS → 返回URL
3. 保存记录 → 只存储URL和TOS key
4. 使用图片 → 直接使用URL (AI批改、页面展示)

禁止:
❌ 不要在数据库中存储base64
❌ 不要在前端和后端之间传输base64（除非是小于100KB的临时预览）
```

#### 规则3: AI提示词配置 ⭐

```
提示词管理:
1. 提示词存储在 ai_prompt_templates 表中
2. 支持多个模板（不同题型使用不同模板）
3. 支持变量替换（如 {step_type}, {requirements}）
4. 教师可以在后台编辑提示词
5. 系统预置默认提示词
```

#### 规则4: AI返回格式 ⭐

```json
{
  "is_correct": true,              // 固定字段: 是否正确
  "confidence": 0.95,              // 固定字段: 置信度
  "score": 100,                    // 固定字段: 得分
  "verification_points": [         // 动态内容: 验证点列表
    "✓ 打开了排序对话框",          // 内容根据实际情况动态生成
    "✓ 主要关键字设置正确：合计",   // 不是固定的几条
    "✓ 排序次序设置正确：升序"     // AI根据图片对比自主判断
  ],
  "error_type": "",                // 固定字段: 错误类型
  "error_details": "",             // 固定字段: 错误详情
  "suggestions": []                // 固定字段: 改进建议
}

注意:
- JSON结构（字段名）是固定的
- verification_points的具体内容是AI动态生成的
- 提示词中要说明格式要求，但不要限定具体内容
```

---

## 3. 系统架构

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                          客户端层                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Web前端     │  │  移动端H5    │  │  管理后台    │          │
│  │  Vue3 + Vite │  │  响应式设计  │  │  Vue3        │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              ↓ HTTPS + JWT Token
┌─────────────────────────────────────────────────────────────────┐
│                       API网关层 (可选)                           │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  Nginx                                                    │ │
│  │  - HTTPS证书  - 反向代理  - 负载均衡  - 请求限流         │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        应用服务层                                │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │  Flask RESTful API (Python 3.11+)                        │ │
│  │  ├─ 路由层 (Blueprint)                                   │ │
│  │  ├─ 业务层 (Service)                                     │ │
│  │  ├─ 数据层 (SQLAlchemy ORM)                             │ │
│  │  └─ 中间件 (Auth, Logging, CORS)                        │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        数据与存储层                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐               │
│  │  MySQL 8.0 │  │ Redis 7.0  │  │  TOS存储   │               │
│  │  结构化数据│  │ Token/缓存 │  │  图片/文件 │               │
│  └────────────┘  └────────────┘  └────────────┘               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      外部服务层                                  │
│  ┌────────────────┐  ┌────────────────┐                        │
│  │  火山引擎AI    │  │ TeacherOnHand  │                        │
│  │  图片智能批改  │  │  用户认证服务  │                        │
│  └────────────────┘  └────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 技术栈选型

| 层级 | 技术 | 版本 | 理由 |
|-----|------|------|------|
| **后端框架** | Flask | 3.0+ | 轻量、灵活、易于扩展 |
| **ORM** | SQLAlchemy | 2.0+ | 成熟的Python ORM |
| **数据库** | MySQL | 8.0+ | 生产级RDBMS |
| **缓存** | Redis | 7.0+ | 高性能缓存 |
| **前端框架** | Vue | 3.4+ | 现代化响应式框架 |
| **构建工具** | Vite | 5.0+ | 快速的开发服务器 |
| **UI组件** | Element Plus | 2.5+ | 企业级UI组件库 |
| **HTTP客户端** | Axios | 1.6+ | Promise based HTTP库 |
| **状态管理** | Pinia | 2.1+ | Vue 3官方推荐 |
| **路由** | Vue Router | 4.2+ | Vue官方路由 |
| **认证** | JWT | - | 无状态Token认证 |
| **文件存储** | 火山引擎TOS | - | 对象存储服务 |
| **AI服务** | 火山引擎ARK | - | 多模态大模型 |
| **容器化** | Docker | 24.0+ | 容器化部署 |
| **Web服务器** | Nginx | 1.24+ | 反向代理 |

### 3.3 项目目录结构

#### 后端目录结构
```
excel-training-backend/
├── app/
│   ├── __init__.py                      # 应用工厂
│   ├── config.py                        # 配置文件
│   │
│   ├── models/                          # 数据模型
│   │   ├── __init__.py
│   │   ├── base.py                     # 基础模型(Mixin)
│   │   ├── user.py                     # 用户模型
│   │   ├── organization.py             # 组织模型（暂时没有）
│   │   ├── experiment.py               # 实验模型
│   │   ├── experiment_step.py          # 步骤模型（暂时没有）
│   │   ├── submission.py               # 提交记录模型
│   │   ├── progress.py                 # 进度模型（暂时没有）
│   │   └── ai_prompt.py                # AI提示词模型 ⭐
│   │
│   ├── services/                        # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── auth_service.py             # 认证服务（暂时没有）
│   │   ├── experiment_service.py       # 实验管理（暂时没有）
│   │   ├── step_service.py             # 步骤管理（暂时没有）
│   │   ├── submission_service.py       # 提交管理
│   │   ├── grading_service.py          # AI批改服务 ⭐
│   │   ├── file_service.py             # 文件服务 ⭐
│   │   ├── prompt_service.py           # 提示词服务 ⭐（暂时没有）
│   │   └── publish_service.py          # 发布服务 ⭐
│   │
│   ├── api/                             # API路由
│   │   ├── __init__.py（暂时没有）
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py                 # 认证API
│   │   │   ├── student.py              # 学生端API
│   │   │   ├── teacher.py              # 教师端API
│   │   │   ├── file.py                 # 文件API ⭐
│   │   │   ├── prompt.py               # 提示词API ⭐
│   │   │   └── admin.py                # 管理员API（暂时没有）
│   │
│   ├── utils/                           # 工具模块
│   │   ├── __init__.py
│   │   ├── jwt_helper.py               # JWT工具
│   │   ├── tos_manager.py              # TOS管理器 ⭐（暂时没有）
│   │   ├── ai_client.py                # AI客户端 ⭐（暂时没有）
│   │   ├── decorators.py               # 装饰器
│   │   ├── validators.py               # 验证器（暂时没有）
│   │   ├── response.py                 # 统一响应
│   │   └── exceptions.py               # 自定义异常
│   │
│   ├── middleware/                      # 中间件（暂时没有）
│   │   ├── __init__.py
│   │   ├── auth_middleware.py          # 认证中间件
│   │   ├── cors_middleware.py          # CORS中间件
│   │   ├── logging_middleware.py       # 日志中间件
│   │   └── error_handler.py            # 错误处理
│   │
│   └── extensions.py                    # 扩展初始化
│
├── migrations/                          # 数据库迁移
│   ├── versions/
│   └── alembic.ini
│
├── tests/                               # 测试
│   ├── unit/
│   ├── integration/
│   └── conftest.py
│
├── scripts/                             # 脚本
│   ├── init_db.py                      # 初始化数据库
│   ├── seed_data.py                    # 填充测试数据
│   └── migrate_from_sqlite.py          # 从SQLite迁移
│
├── logs/                                # 日志文件
│
├── requirements.txt                     # Python依赖
├── requirements-dev.txt                 # 开发依赖
├── .env                                 # 环境变量
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── run.py                               # 启动文件
└── README.md
```

#### 前端目录结构
```
excel-training-frontend/
├── public/（暂时没有）
│   ├── favicon.ico
│   └── index.html
│
├── src/
│   ├── main.js                          # 入口文件
│   ├── App.vue                          # 根组件
│   │
│   ├── router/                          # 路由配置
│   │   ├── index.js
│   │   └── guards.js                   # 路由守卫（暂时没有）
│   │
│   ├── stores/                          # Pinia状态
│   │   ├── auth.js                     # 认证状态（暂时没有）
│   │   ├── experiment.js               # 实验状态（暂时没有）
│   │   ├── submission.js               # 提交状态（暂时没有）
│   │   ├── user.js                     # 用户状态
│   │   └── prompt.js                   # 提示词状态 ⭐（暂时没有）
│   │
│   ├── views/                           # 页面组件
│   │   ├── Login.vue                   # 登录页
│   │   ├── Home.vue                    # 首页（暂时没有）
│   │   │
│   │   ├── student/                    # 学生端页面
│   │   │   ├── ExperimentList.vue     # 实验列表
│   │   │   ├── ExperimentDetail.vue   # 实验详情
│   │   │   ├── Layout.vue             # 登出页面
│   │   │   ├── Practice.vue           # 练习页面（暂时没有）
│   │   │   └── Results.vue            # 成绩查看（暂时没有）
│   │   │
│   │   └── teacher/                    # 教师端页面
│   │       ├── ExperimentManage.vue   # 实验管理（暂时没有）
│   │       ├── ExperimentEdit.vue   # 实验编辑
│   │   │   ├── Layout.vue             # 登出页面
│   │       ├── StepEditor.vue         # 步骤编辑（暂时没有）
│   │       ├── PromptEditor.vue       # 提示词编辑 ⭐（暂时没有）
│   │       └── StudentProgress.vue    # 学生进度（暂时没有）
│   │
│   ├── components/                      # 通用组件
│   │   ├── Layout/
│   │   │   ├── StudentLayout.vue
│   │   │   ├── TeacherLayout.vue
│   │   │   └── AdminLayout.vue
│   │   │
│   │   ├── Common/
│   │   │   ├── ImageUploader.vue      # 图片上传 ⭐
│   │   │   ├── ImagePreview.vue       # 图片预览
│   │   │   ├── Loading.vue
│   │   │   └── Empty.vue
│   │   │
│   │   └── Business/
│   │       ├── StepCard.vue           # 步骤卡片
│   │       ├── GradingResult.vue      # 批改结果
│   │       ├── ProgressBar.vue        # 进度条
│   │       └── StatusBadge.vue        # 状态徽章
│   │
│   ├── api/                             # API调用
│   │   ├── index.js                    # axios配置
│   │   ├── auth.js                     # 认证API
│   │   ├── experiment.js               # 实验API
│   │   ├── submission.js               # 提交API
│   │   ├── file.js                     # 文件API ⭐
│   │   └── prompt.js                   # 提示词API ⭐
│   │
│   ├── utils/                           # 工具函数
│   │   ├── request.js                  # 请求封装
│   │   ├── auth.js                     # 认证工具
│   │   ├── upload.js                   # 上传工具 ⭐
│   │   ├── validators.js               # 表单验证
│   │   └── formatters.js               # 格式化函数
│   │
│   ├── assets/                          # 静态资源
│   │   ├── styles/
│   │   │   ├── main.css
│   │   │   └── variables.css
│   │   └── images/
│   │
│   └── constants/                       # 常量定义
│       ├── status.js                   # 状态常量
│       └── errors.js                   # 错误码
│
├── .env.development                     # 开发环境变量
├── .env.production                      # 生产环境变量
├── package.json
├── vite.config.js
├── .gitignore
├── Dockerfile
└── README.md
```

---

## 4. 数据库设计

### 4.1 数据库表清单

| 序号 | 表名 | 说明 | 优先级 |
|-----|------|------|--------|
| 1 | users | 用户表 | P0 |
| 2 | organizations | 组织表 | P1 |
| 3 | experiments | 实验表 | P0 |
| 4 | experiment_objectives | 实验目的表 | P0 |
| 5 | experiment_steps | 实验步骤表 | P0 |
| 6 | experiment_step_images | 步骤标准图片表 | P0 |
| 7 | user_submissions | 学生提交记录表 | P0 |
| 8 | user_progress | 学生进度表 | P0 |
| 9 | ai_prompt_templates | AI提示词模板表 ⭐ | P0 |
| 10 | system_config | 系统配置表 | P1 |

### 4.2 完整表结构SQL

```sql
-- =====================================================
-- 1. 用户表
-- =====================================================
CREATE TABLE users (
    user_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE COMMENT '用户名',
    real_name VARCHAR(100) COMMENT '真实姓名',
    email VARCHAR(255) UNIQUE COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    
    -- 角色和权限
    role ENUM('student', 'teacher', 'admin') NOT NULL DEFAULT 'student' COMMENT '角色',
    org_id BIGINT COMMENT '组织ID',
    
    -- 认证信息
    password_hash VARCHAR(255) COMMENT '密码哈希',
    external_user_id VARCHAR(100) COMMENT '外部系统用户ID（teacheronhand）',
    
    -- 状态
    status ENUM('active', 'inactive', 'banned') DEFAULT 'active' COMMENT '账户状态',
    
    -- 软删除
    is_deleted TINYINT(1) DEFAULT 0 COMMENT '是否删除',
    deleted_at DATETIME NULL COMMENT '删除时间',
    deleted_by BIGINT NULL COMMENT '删除人ID',
    
    -- 时间戳
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login_at DATETIME COMMENT '最后登录时间',
    
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_org_id (org_id),
    INDEX idx_is_deleted (is_deleted),
    INDEX idx_external_user_id (external_user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- =====================================================
-- 2. 组织表（可选）
-- =====================================================
CREATE TABLE organizations (
    org_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    org_name VARCHAR(255) NOT NULL COMMENT '组织名称',
    org_code VARCHAR(100) UNIQUE COMMENT '组织代码',
    org_type ENUM('school', 'company', 'training_center', 'other') DEFAULT 'school',
    parent_org_id BIGINT COMMENT '父组织ID',
    
    -- 联系信息
    contact_name VARCHAR(100) COMMENT '联系人',
    contact_email VARCHAR(255) COMMENT '联系邮箱',
    contact_phone VARCHAR(20) COMMENT '联系电话',
    address TEXT COMMENT '地址',
    
    -- 状态
    status ENUM('active', 'inactive') DEFAULT 'active',
    
    -- 软删除
    is_deleted TINYINT(1) DEFAULT 0,
    deleted_at DATETIME NULL,
    deleted_by BIGINT NULL,
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_parent_org_id (parent_org_id),
    INDEX idx_org_code (org_code),
    INDEX idx_is_deleted (is_deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='组织表';

-- =====================================================
-- 3. 实验表 ⭐ 重点：增加发布状态
-- =====================================================
CREATE TABLE experiments (
    experiment_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    experiment_name VARCHAR(255) NOT NULL COMMENT '实验名称',
    description TEXT COMMENT '实验描述',
    difficulty ENUM('初级', '中级', '高级') DEFAULT '初级' COMMENT '难度等级',
    estimated_time INT COMMENT '预计完成时间（分钟）',
    
    -- 数据文件（使用TOS URL）⭐
    data_file_name VARCHAR(255) COMMENT '数据文件名',
    data_file_tos_key VARCHAR(500) COMMENT 'TOS对象键',
    data_file_url TEXT COMMENT '数据文件URL',
    data_file_size INT COMMENT '文件大小（字节）',
    
    -- 创建者和组织
    created_by BIGINT NOT NULL COMMENT '创建者ID',
    org_id BIGINT COMMENT '所属组织ID',
    
    -- 状态 ⭐ 重点
    status ENUM('draft', 'active', 'archived') DEFAULT 'draft' COMMENT '状态：草稿/已发布/已归档',
    published_at DATETIME COMMENT '发布时间',
    published_by BIGINT COMMENT '发布人ID',
    
    -- 软删除
    is_deleted TINYINT(1) DEFAULT 0,
    deleted_at DATETIME NULL,
    deleted_by BIGINT NULL,
    
    -- 时间戳
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_created_by (created_by),
    INDEX idx_org_id (org_id),
    INDEX idx_status (status),
    INDEX idx_is_deleted (is_deleted),
    INDEX idx_published_at (published_at),
    FULLTEXT INDEX ft_idx_search (experiment_name, description),
    
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='实验表';

-- =====================================================
-- 4. 实验目的表
-- =====================================================
CREATE TABLE experiment_objectives (
    objective_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    experiment_id BIGINT NOT NULL,
    objective_order INT NOT NULL COMMENT '顺序号',
    objective_text TEXT NOT NULL COMMENT '目的描述',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_experiment_id (experiment_id),
    INDEX idx_experiment_order (experiment_id, objective_order),
    
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='实验目的表';

-- =====================================================
-- 5. 实验步骤表 ⭐ 重点：只使用URL
-- =====================================================
CREATE TABLE experiment_steps (
    step_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    experiment_id BIGINT NOT NULL,
    step_order INT NOT NULL COMMENT '步骤顺序',
    
    -- 步骤基本信息
    step_type VARCHAR(50) NOT NULL COMMENT '步骤类型（排序/筛选/公式等）',
    step_title VARCHAR(255) NOT NULL COMMENT '步骤标题',
    requirements TEXT NOT NULL COMMENT '操作要求',
    expected_result TEXT COMMENT '预期结果描述',
    
    -- 标准答案图片（单图向后兼容）⭐ 只存URL
    standard_image_tos_key VARCHAR(500) COMMENT '标准图片TOS键',
    standard_image_url TEXT COMMENT '标准图片URL',
    standard_image_size INT COMMENT '图片大小（字节）',
    
    -- 多图支持标记
    use_multiple_images TINYINT(1) DEFAULT 0 COMMENT '是否使用多张标准图片',
    
    -- 文本步骤说明
    text_steps JSON COMMENT '文本步骤说明（JSON数组）',
    
    -- 视频教程 ⭐ 只存URL
    video_tos_key VARCHAR(500) COMMENT '视频TOS键',
    video_url TEXT COMMENT '视频URL',
    video_title VARCHAR(255) COMMENT '视频标题',
    video_duration INT COMMENT '视频时长（秒）',
    video_size INT COMMENT '视频大小（字节）',
    
    -- AI提示词模板关联 ⭐
    prompt_template_id BIGINT COMMENT '使用的提示词模板ID',
    
    -- 软删除
    is_deleted TINYINT(1) DEFAULT 0,
    deleted_at DATETIME NULL,
    deleted_by BIGINT NULL,
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_experiment_id (experiment_id),
    INDEX idx_experiment_order (experiment_id, step_order),
    INDEX idx_step_type (step_type),
    INDEX idx_is_deleted (is_deleted),
    INDEX idx_prompt_template (prompt_template_id),
    
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    FOREIGN KEY (prompt_template_id) REFERENCES ai_prompt_templates(template_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='实验步骤表';

-- =====================================================
-- 6. 步骤标准答案图片表（多图支持）⭐ 只存URL
-- =====================================================
CREATE TABLE experiment_step_images (
    image_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    step_id BIGINT NOT NULL,
    image_order INT NOT NULL COMMENT '图片顺序',
    
    -- 图片信息 ⭐ 只存URL
    image_tos_key VARCHAR(500) NOT NULL COMMENT '图片TOS键',
    image_url TEXT NOT NULL COMMENT '图片URL',
    image_size INT COMMENT '图片大小（字节）',
    image_description TEXT COMMENT '图片说明',
    image_width INT COMMENT '图片宽度',
    image_height INT COMMENT '图片高度',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_step_id (step_id),
    INDEX idx_step_order (step_id, image_order),
    
    FOREIGN KEY (step_id) REFERENCES experiment_steps(step_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='步骤标准答案图片表';

-- =====================================================
-- 7. 学生提交记录表 ⭐ 只存URL
-- =====================================================
CREATE TABLE user_submissions (
    submission_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    experiment_id BIGINT NOT NULL,
    step_id BIGINT NOT NULL,
    
    -- 提交的图片 ⭐ 只存URL
    submitted_image_tos_key VARCHAR(500) NOT NULL COMMENT '提交图片TOS键',
    submitted_image_url TEXT NOT NULL COMMENT '提交图片URL',
    submitted_image_size INT COMMENT '图片大小（字节）',
    
    -- AI批改结果
    is_correct TINYINT(1) COMMENT '是否正确（0/1/NULL表示无法判断）',
    confidence DECIMAL(5,4) COMMENT '置信度（0.0000-1.0000）',
    score INT COMMENT '得分（0-100）',
    feedback_text TEXT COMMENT '反馈文本',
    error_type VARCHAR(100) COMMENT '错误类型',
    error_details TEXT COMMENT '错误详情',
    verification_points JSON COMMENT '验证点列表（JSON数组）',
    suggestions JSON COMMENT '改进建议（JSON数组）',
    
    -- AI原始返回（调试用）
    ai_raw_response TEXT COMMENT 'AI原始返回JSON',
    
    -- 批改信息
    graded_at DATETIME COMMENT '批改完成时间',
    grading_method ENUM('ai', 'manual') DEFAULT 'ai' COMMENT '批改方式',
    grading_duration INT COMMENT '批改耗时（毫秒）',
    ai_model_version VARCHAR(100) COMMENT 'AI模型版本',
    
    -- 软删除
    is_deleted TINYINT(1) DEFAULT 0,
    deleted_at DATETIME NULL,
    
    submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
    
    INDEX idx_user_id (user_id),
    INDEX idx_step_id (step_id),
    INDEX idx_experiment_id (experiment_id),
    INDEX idx_user_step (user_id, step_id),
    INDEX idx_is_correct (is_correct),
    INDEX idx_submitted_at (submitted_at),
    INDEX idx_is_deleted (is_deleted),
    
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    FOREIGN KEY (step_id) REFERENCES experiment_steps(step_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='学生提交记录表';

-- =====================================================
-- 8. 学生进度表
-- =====================================================
CREATE TABLE user_progress (
    progress_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    experiment_id BIGINT NOT NULL,
    
    -- 进度信息
    current_step_order INT DEFAULT 1 COMMENT '当前步骤顺序',
    total_steps INT COMMENT '总步骤数',
    completed_steps INT DEFAULT 0 COMMENT '已完成步骤数',
    
    -- 统计信息
    status ENUM('not_started', 'in_progress', 'completed') DEFAULT 'not_started',
    total_score INT DEFAULT 0 COMMENT '总得分',
    total_attempts INT DEFAULT 0 COMMENT '总尝试次数',
    
    -- 时间信息
    started_at DATETIME COMMENT '开始时间',
    completed_at DATETIME COMMENT '完成时间',
    total_duration INT COMMENT '总耗时（秒）',
    last_active_at DATETIME COMMENT '最后活跃时间',
    
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE KEY uk_user_experiment (user_id, experiment_id),
    INDEX idx_user_id (user_id),
    INDEX idx_experiment_id (experiment_id),
    INDEX idx_status (status),
    INDEX idx_completed_at (completed_at),
    
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='学生进度表';

-- =====================================================
-- 9. AI提示词模板表 ⭐ 新增
-- =====================================================
CREATE TABLE ai_prompt_templates (
    template_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    template_name VARCHAR(255) NOT NULL COMMENT '模板名称',
    template_code VARCHAR(100) NOT NULL UNIQUE COMMENT '模板代码（如 sort_basic）',
    template_category VARCHAR(50) COMMENT '模板分类（排序/筛选/公式等）',
    
    -- 提示词内容
    prompt_content TEXT NOT NULL COMMENT '提示词内容（支持变量替换）',
    system_prompt TEXT COMMENT '系统提示词（可选）',
    
    -- 变量说明
    variables JSON COMMENT '可用变量列表（如 {step_type}, {requirements}）',
    
    -- 返回格式要求
    expected_format JSON COMMENT '期望的返回JSON格式',
    
    -- 版本控制
    version VARCHAR(20) DEFAULT '1.0' COMMENT '版本号',
    is_default TINYINT(1) DEFAULT 0 COMMENT '是否为默认模板',
    
    -- 状态
    status ENUM('active', 'inactive', 'archived') DEFAULT 'active',
    
    -- 创建者
    created_by BIGINT COMMENT '创建者ID',
    
    -- 使用统计
    usage_count INT DEFAULT 0 COMMENT '使用次数',
    success_count INT DEFAULT 0 COMMENT '成功次数',
    last_used_at DATETIME COMMENT '最后使用时间',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_template_code (template_code),
    INDEX idx_category (template_category),
    INDEX idx_status (status),
    INDEX idx_is_default (is_default),
    
    FOREIGN KEY (created_by) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI提示词模板表';

-- =====================================================
-- 10. 系统配置表
-- =====================================================
CREATE TABLE system_config (
    config_key VARCHAR(100) PRIMARY KEY,
    config_value TEXT COMMENT '配置值',
    config_type ENUM('string', 'int', 'boolean', 'json') DEFAULT 'string',
    config_description TEXT COMMENT '配置描述',
    is_public TINYINT(1) DEFAULT 0 COMMENT '是否公开（前端可见）',
    
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by BIGINT COMMENT '更新人'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- =====================================================
-- 插入默认配置
-- =====================================================
INSERT INTO system_config (config_key, config_value, config_type, config_description, is_public) VALUES
('ai_model_endpoint', 'ep-20250725094825-n4mmk', 'string', '火山引擎AI模型接入点', 0),
('ai_base_url', 'https://ark.cn-beijing.volces.com/api/v3', 'string', '火山引擎API Base URL', 0),
('max_image_size', '5242880', 'int', '最大图片大小（5MB）', 1),
('max_video_size', '52428800', 'int', '最大视频大小（50MB）', 1),
('confidence_threshold', '0.6', 'string', 'AI判断置信度阈值', 0),
('jwt_expire_hours', '24', 'int', 'JWT过期时间（小时）', 0),
('allow_register', 'false', 'boolean', '是否允许自主注册', 1),
('tos_url_expire_days', '7', 'int', 'TOS预签名URL有效期（天）', 0);

-- =====================================================
-- 插入默认AI提示词模板 ⭐
-- =====================================================
INSERT INTO ai_prompt_templates (template_name, template_code, template_category, prompt_content, variables, expected_format, is_default, version, created_at) VALUES 
(
    '通用Excel操作批改模板',
    'excel_general',
    'general',
    '你是Excel操作评估专家。现在要批改学生的Excel操作是否正确。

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

现在请开始评估。',
    '{"step_type": "步骤类型", "step_title": "步骤标题", "requirements": "操作要求", "expected_result": "预期结果"}',
    '{"is_correct": "boolean/null", "confidence": "0.0-1.0", "score": "0-100", "verification_points": ["array"], "error_type": "string", "error_details": "string", "suggestions": ["array"]}',
    1,
    '1.0',
    CURRENT_TIMESTAMP
);
```

### 4.3 数据库索引策略

```sql
-- 为高频查询添加组合索引
CREATE INDEX idx_submission_user_exp_step 
ON user_submissions(user_id, experiment_id, step_id);

CREATE INDEX idx_submission_correct_score 
ON user_submissions(is_correct, score, experiment_id);

CREATE INDEX idx_progress_status_user 
ON user_progress(status, user_id);

CREATE INDEX idx_experiment_status_published 
ON experiments(status, published_at);
```

---

## 5. API接口设计

### 5.1 统一响应格式

```json
{
  "success": true,              // 是否成功
  "code": 200,                  // HTTP状态码
  "message": "操作成功",         // 消息文本
  "data": {},                   // 响应数据
  "timestamp": "2025-01-21T12:00:00Z"  // 服务器时间戳
}
```

### 5.2 状态码规范

| 状态码 | 说明 | 场景 |
|-------|------|------|
| 200 | 成功 | 查询、更新成功 |
| 201 | 已创建 | 创建资源成功 |
| 204 | 无内容 | 删除成功（无返回） |
| 400 | 请求错误 | 参数错误、验证失败 |
| 401 | 未授权 | Token无效/过期 |
| 403 | 禁止访问 | 权限不足 |
| 404 | 未找到 | 资源不存在 |
| 409 | 冲突 | 资源已存在、状态冲突 |
| 422 | 无法处理 | 业务逻辑错误 |
| 500 | 服务器错误 | 内部错误 |

### 5.3 API接口清单

#### 5.3.1 认证相关API
```
POST   /api/v1/auth/callback         # 接收TeacherOnHand回调
POST   /api/v1/auth/refresh          # 刷新Token
POST   /api/v1/auth/logout           # 登出
GET    /api/v1/auth/verify           # 验证Token有效性
GET    /api/v1/auth/user             # 获取当前用户信息
```

#### 5.3.2 文件管理API ⭐
```
POST   /api/v1/files/upload          # 上传文件到TOS
GET    /api/v1/files/url/:tosKey     # 获取文件访问URL
DELETE /api/v1/files/:tosKey         # 删除文件
```

#### 5.3.3 学生端API
```
# 实验相关
GET    /api/v1/student/experiments              # 获取已发布实验列表
GET    /api/v1/student/experiments/:id          # 获取实验详情
GET    /api/v1/student/experiments/:id/steps    # 获取实验步骤

# 练习相关
POST   /api/v1/student/experiments/:id/start    # 开始实验
POST   /api/v1/student/submissions              # 提交作业（上传截图）
GET    /api/v1/student/submissions/:id          # 获取提交详情

# 进度和成绩
GET    /api/v1/student/progress/:expId          # 获取实验进度
GET    /api/v1/student/results/:expId           # 获取实验成绩
GET    /api/v1/student/submissions/history      # 获取提交历史
```

#### 5.3.4 教师端API
```
# 实验管理
GET    /api/v1/teacher/experiments              # 获取实验列表（含草稿）
POST   /api/v1/teacher/experiments              # 创建实验（默认draft）
GET    /api/v1/teacher/experiments/:id          # 获取实验详情
PUT    /api/v1/teacher/experiments/:id          # 更新实验
DELETE /api/v1/teacher/experiments/:id          # 删除实验（软删除）
POST   /api/v1/teacher/experiments/:id/restore  # 恢复删除的实验

# 发布管理 ⭐
POST   /api/v1/teacher/experiments/:id/publish  # 发布实验
POST   /api/v1/teacher/experiments/:id/archive  # 归档实验
POST   /api/v1/teacher/experiments/:id/activate # 重新激活

# 步骤管理
GET    /api/v1/teacher/experiments/:id/steps    # 获取步骤列表
POST   /api/v1/teacher/experiments/:id/steps    # 添加步骤
PUT    /api/v1/teacher/steps/:stepId            # 更新步骤
DELETE /api/v1/teacher/steps/:stepId            # 删除步骤（软删除）
POST   /api/v1/teacher/steps/:stepId/restore    # 恢复删除的步骤

# 标准答案图片管理 ⭐
POST   /api/v1/teacher/steps/:stepId/images     # 上传标准答案图片
PUT    /api/v1/teacher/step-images/:imageId     # 更新图片信息
DELETE /api/v1/teacher/step-images/:imageId     # 删除图片

# 学生数据查看
GET    /api/v1/teacher/students/progress        # 查看所有学生进度
GET    /api/v1/teacher/students/:userId/progress # 查看指定学生进度
GET    /api/v1/teacher/students/:userId/submissions # 查看学生提交记录
GET    /api/v1/teacher/experiments/:id/statistics   # 获取实验统计数据
```

#### 5.3.5 提示词管理API ⭐
```
GET    /api/v1/prompts                   # 获取提示词模板列表
GET    /api/v1/prompts/:id               # 获取提示词详情
POST   /api/v1/prompts                   # 创建提示词模板
PUT    /api/v1/prompts/:id               # 更新提示词
DELETE /api/v1/prompts/:id               # 删除提示词
GET    /api/v1/prompts/default/:category # 获取默认模板
POST   /api/v1/prompts/:id/test          # 测试提示词
```

### 5.4 核心API详细说明

#### 5.4.1 文件上传API ⭐

```http
POST /api/v1/files/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

请求体:
{
  "file": <binary>,           # 文件二进制数据
  "folder": "standards",      # 存储文件夹 (standards/submissions/data_files)
  "filename": "image.png"     # 原始文件名（可选）
}

响应:
{
  "success": true,
  "code": 200,
  "message": "上传成功",
  "data": {
    "tos_key": "standards/20250121/uuid.png",
    "url": "https://excel-training.tos-cn-beijing.volces.com/...",
    "size": 245678,
    "content_type": "image/png",
    "expires_at": "2025-01-28T12:00:00Z"  # URL过期时间
  },
  "timestamp": "2025-01-21T12:00:00Z"
}
```

#### 5.4.2 提交作业API ⭐

```http
POST /api/v1/student/submissions
Authorization: Bearer <token>
Content-Type: application/json

请求体:
{
  "experiment_id": 1,
  "step_id": 5,
  "image_url": "https://tos.../submitted_image.png"  # ⭐ 使用URL
}

响应:
{
  "success": true,
  "code": 200,
  "message": "提交成功，批改完成",
  "data": {
    "submission_id": 12345,
    "grading_result": {
      "is_correct": true,
      "confidence": 0.95,
      "score": 100,
      "verification_points": [
        "✓ 打开了排序对话框",
        "✓ 主要关键字设置正确：合计",
        "✓ 排序次序设置正确：升序",
        "✓ 数据排列顺序完全正确"
      ],
      "error_type": "",
      "error_details": "",
      "suggestions": []
    },
    "submitted_at": "2025-01-21T12:00:00Z",
    "graded_at": "2025-01-21T12:00:03Z",
    "grading_duration": 2856  # 批改耗时（毫秒）
  },
  "timestamp": "2025-01-21T12:00:03Z"
}

错误示例（批改失败）:
{
  "success": false,
  "code": 422,
  "message": "AI批改失败",
  "data": {
    "submission_id": 12345,
    "error": "AI服务暂时不可用，请稍后重试"
  },
  "timestamp": "2025-01-21T12:00:03Z"
}
```

#### 5.4.3 发布实验API ⭐

```http
POST /api/v1/teacher/experiments/:id/publish
Authorization: Bearer <token>

响应:
{
  "success": true,
  "code": 200,
  "message": "实验已发布",
  "data": {
    "experiment_id": 1,
    "experiment_name": "Excel数据排序",
    "status": "active",
    "published_at": "2025-01-21T12:00:00Z",
    "published_by": 100
  },
  "timestamp": "2025-01-21T12:00:00Z"
}

错误示例（无步骤）:
{
  "success": false,
  "code": 422,
  "message": "发布失败：实验必须至少包含1个步骤",
  "timestamp": "2025-01-21T12:00:00Z"
}
```

#### 5.4.4 添加步骤API ⭐

```http
POST /api/v1/teacher/experiments/:id/steps
Authorization: Bearer <token>
Content-Type: application/json

请求体:
{
  "step_order": 1,
  "step_type": "排序",
  "step_title": "按合计和姓名排序",
  "requirements": "按照"合计"作为第一关键字降序排列...",
  "expected_result": "合计最少的在最前面",
  "text_steps": [
    "选中数据区域A1:D10",
    "点击"数据"选项卡",
    "点击"排序"按钮"
  ],
  "standard_image_url": "https://tos.../standard_1.png",  # ⭐ URL
  "video_url": "https://tos.../video_1.mp4",              # ⭐ URL
  "prompt_template_id": 1  # ⭐ 使用的提示词模板ID
}

响应:
{
  "success": true,
  "code": 201,
  "message": "步骤已添加",
  "data": {
    "step_id": 10,
    "step_order": 1,
    "step_title": "按合计和姓名排序",
    "standard_image_url": "https://tos.../standard_1.png",
    "created_at": "2025-01-21T12:00:00Z"
  },
  "timestamp": "2025-01-21T12:00:00Z"
}
```

#### 5.4.5 创建提示词模板API ⭐

```http
POST /api/v1/prompts
Authorization: Bearer <token>
Content-Type: application/json

请求体:
{
  "template_name": "排序操作批改模板",
  "template_code": "sort_operations",
  "template_category": "sort",
  "prompt_content": "你是Excel排序操作评估专家...\n\n【任务信息】\n步骤类型：{step_type}\n...",
  "variables": {
    "step_type": "步骤类型",
    "step_title": "步骤标题",
    "requirements": "操作要求"
  },
  "expected_format": {
    "is_correct": "boolean/null",
    "confidence": "0.0-1.0",
    "score": "0-100",
    "verification_points": ["array"],
    "error_type": "string",
    "error_details": "string",
    "suggestions": ["array"]
  }
}

响应:
{
  "success": true,
  "code": 201,
  "message": "提示词模板已创建",
  "data": {
    "template_id": 5,
    "template_name": "排序操作批改模板",
    "template_code": "sort_operations",
    "created_at": "2025-01-21T12:00:00Z"
  },
  "timestamp": "2025-01-21T12:00:00Z"
}
```

---

## 6. 核心功能实现

### 6.1 文件上传服务 ⭐

```python
# app/services/file_service.py
"""
文件服务 - 处理所有文件上传到TOS
"""

import tos
from tos import HttpMethodType
import os
import uuid
import mimetypes
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.config import Config
from app.utils.exceptions import FileUploadError

class FileService:
    """文件上传服务"""
    
    def __init__(self):
        """初始化TOS客户端"""
        self.client = tos.TosClientV2(
            Config.TOS_ACCESS_KEY,
            Config.TOS_SECRET_KEY,
            Config.TOS_ENDPOINT,
            Config.TOS_REGION
        )
        self.bucket = Config.TOS_BUCKET
    
    def upload_image(self, file_content: bytes, filename: str, 
                    folder: str = 'uploads') -> Dict:
        """
        上传图片到TOS
        
        Args:
            file_content: 文件二进制内容
            filename: 原始文件名
            folder: 存储文件夹 (standards/submissions/data_files)
            
        Returns:
            {
                'tos_key': 'standards/20250121/uuid.png',
                'url': 'https://...',
                'size': 245678,
                'content_type': 'image/png',
                'expires_at': '2025-01-28T12:00:00Z'
            }
        """
        # 验证文件
        if len(file_content) > Config.MAX_IMAGE_SIZE:
            raise FileUploadError(f"图片大小超过限制（最大{Config.MAX_IMAGE_SIZE/1024/1024:.1f}MB）")
        
        # 验证文件类型
        content_type = self._get_content_type(filename)
        if not content_type.startswith('image/'):
            raise FileUploadError("只支持图片文件（PNG、JPG）")
        
        # 生成唯一文件名
        ext = os.path.splitext(filename)[1] or '.png'
        date_path = datetime.now().strftime('%Y%m%d')
        unique_name = f"{uuid.uuid4()}{ext}"
        tos_key = f"{folder}/{date_path}/{unique_name}"
        
        try:
            # 上传到TOS
            self.client.put_object(
                bucket=self.bucket,
                key=tos_key,
                content=file_content,
                content_type=content_type
            )
            
            # 生成预签名URL（7天有效）
            expires = int(Config.TOS_URL_EXPIRE_DAYS) * 86400
            pre_signed = self.client.pre_signed_url(
                HttpMethodType.Http_Method_Get,
                self.bucket,
                tos_key,
                expires=expires
            )
            
            expires_at = datetime.now() + timedelta(days=Config.TOS_URL_EXPIRE_DAYS)
            
            return {
                'tos_key': tos_key,
                'url': pre_signed.signed_url,
                'size': len(file_content),
                'content_type': content_type,
                'expires_at': expires_at.isoformat()
            }
            
        except Exception as e:
            raise FileUploadError(f"上传失败: {str(e)}")
    
    def upload_video(self, file_content: bytes, filename: str) -> Dict:
        """上传视频到TOS（类似图片）"""
        if len(file_content) > Config.MAX_VIDEO_SIZE:
            raise FileUploadError(f"视频大小超过限制（最大{Config.MAX_VIDEO_SIZE/1024/1024:.1f}MB）")
        
        return self.upload_image(file_content, filename, folder='videos')
    
    def upload_data_file(self, file_content: bytes, filename: str) -> Dict:
        """上传数据文件（Excel等）"""
        return self.upload_image(file_content, filename, folder='data_files')
    
    def get_download_url(self, tos_key: str, expires: int = 3600) -> str:
        """
        获取文件下载URL
        
        Args:
            tos_key: TOS对象键
            expires: 有效期（秒）
            
        Returns:
            预签名URL
        """
        try:
            pre_signed = self.client.pre_signed_url(
                HttpMethodType.Http_Method_Get,
                self.bucket,
                tos_key,
                expires=expires
            )
            return pre_signed.signed_url
        except Exception as e:
            raise FileUploadError(f"获取下载链接失败: {str(e)}")
    
    def delete_file(self, tos_key: str):
        """删除文件"""
        try:
            self.client.delete_object(self.bucket, tos_key)
        except Exception as e:
            raise FileUploadError(f"删除文件失败: {str(e)}")
    
    @staticmethod
    def _get_content_type(filename: str) -> str:
        """获取文件MIME类型"""
        content_type, _ = mimetypes.guess_type(filename)
        return content_type or 'application/octet-stream'


# app/api/v1/file.py
"""文件上传API"""

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from app.services.file_service import FileService
from app.utils.decorators import require_auth
from app.utils.response import success_response, error_response
from app.utils.exceptions import FileUploadError

bp = Blueprint('file', __name__, url_prefix='/api/v1/files')
file_service = FileService()

@bp.route('/upload', methods=['POST'])
@require_auth()
def upload_file():
    """
    上传文件
    
    请求:
        - file: 文件（multipart/form-data）
        - folder: 文件夹（可选，默认uploads）
    """
    if 'file' not in request.files:
        return error_response('没有上传文件', code=400)
    
    file = request.files['file']
    if file.filename == '':
        return error_response('文件名为空', code=400)
    
    # 安全的文件名
    filename = secure_filename(file.filename)
    folder = request.form.get('folder', 'uploads')
    
    # 读取文件内容
    file_content = file.read()
    
    try:
        # 根据folder选择上传方法
        if folder in ['standards', 'submissions']:
            result = file_service.upload_image(file_content, filename, folder)
        elif folder == 'videos':
            result = file_service.upload_video(file_content, filename)
        elif folder == 'data_files':
            result = file_service.upload_data_file(file_content, filename)
        else:
            result = file_service.upload_image(file_content, filename, folder)
        
        return success_response(data=result, message="上传成功")
        
    except FileUploadError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        return error_response(f"上传失败: {str(e)}", code=500)

@bp.route('/url/<path:tos_key>', methods=['GET'])
@require_auth()
def get_file_url(tos_key):
    """
    获取文件访问URL
    
    路径参数:
        - tos_key: TOS对象键
    
    查询参数:
        - expires: 有效期（秒，可选，默认3600）
    """
    expires = request.args.get('expires', 3600, type=int)
    
    try:
        url = file_service.get_download_url(tos_key, expires)
        return success_response(data={'url': url})
    except Exception as e:
        return error_response(str(e), code=404)

@bp.route('/<path:tos_key>', methods=['DELETE'])
@require_auth(required_role='teacher')
def delete_file(tos_key):
    """删除文件（仅教师）"""
    try:
        file_service.delete_file(tos_key)
        return success_response(message="删除成功")
    except Exception as e:
        return error_response(str(e), code=500)
```

### 6.2 AI批改服务 ⭐

```python
# app/services/grading_service.py
"""
AI批改服务 - 使用可配置提示词
"""

import json
import re
import time
from typing import Dict, Optional
from volcenginesdkarkruntime import Ark
from app.config import Config
from app.models.ai_prompt import AIPromptTemplate
from app.services.file_service import FileService
from app.utils.exceptions import GradingError

class GradingService:
    """AI批改服务"""
    
    def __init__(self):
        """初始化AI客户端"""
        self.client = Ark(
            base_url=Config.AI_BASE_URL,
            api_key=Config.ARK_API_KEY
        )
        self.model_endpoint = Config.AI_MODEL_ENDPOINT
        self.file_service = FileService()
    
    def grade_submission(self, student_image_url: str, 
                        standard_image_url: str,
                        step_info: Dict,
                        prompt_template_id: Optional[int] = None) -> Dict:
        """
        批改学生提交
        
        Args:
            student_image_url: 学生提交的图片URL
            standard_image_url: 标准答案图片URL
            step_info: 步骤信息
            prompt_template_id: 提示词模板ID（可选）
            
        Returns:
            批改结果字典
        """
        start_time = time.time()
        
        try:
            # 1. 构建提示词
            prompt = self._build_prompt(step_info, prompt_template_id)
            
            # 2. 调用AI API
            response = self.client.chat.completions.create(
                model=self.model_endpoint,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": student_image_url}},
                        {"type": "image_url", "image_url": {"url": standard_image_url}}
                    ]
                }],
                extra_headers={'x-is-encrypted': 'true'}
            )
            
            # 3. 解析结果
            content = response.choices[0].message.content
            result = self._parse_ai_response(content)
            
            # 4. 计算耗时
            duration = int((time.time() - start_time) * 1000)
            result['grading_duration'] = duration
            result['ai_model_version'] = self.model_endpoint
            
            # 5. 保存原始返回（调试用）
            result['ai_raw_response'] = content
            
            return result
            
        except Exception as e:
            return {
                'is_correct': None,
                'confidence': 0.0,
                'score': 0,
                'error_details': f'批改失败: {str(e)}',
                'verification_points': [],
                'error_type': '系统错误',
                'suggestions': [],
                'grading_duration': int((time.time() - start_time) * 1000)
            }
    
    def _build_prompt(self, step_info: Dict, 
                     prompt_template_id: Optional[int] = None) -> str:
        """
        构建AI提示词（使用模板）
        
        Args:
            step_info: 步骤信息
            prompt_template_id: 模板ID
            
        Returns:
            完整的提示词
        """
        # 获取模板
        if prompt_template_id:
            template = AIPromptTemplate.query.get(prompt_template_id)
        else:
            # 使用默认模板
            template = AIPromptTemplate.query.filter_by(
                is_default=True,
                status='active'
            ).first()
        
        if not template:
            raise GradingError("未找到可用的提示词模板")
        
        # 变量替换
        prompt = template.prompt_content
        variables = {
            'step_type': step_info.get('step_type', ''),
            'step_title': step_info.get('step_title', ''),
            'requirements': step_info.get('requirements', ''),
            'expected_result': step_info.get('expected_result', '')
        }
        
        for key, value in variables.items():
            prompt = prompt.replace(f'{{{key}}}', value)
        
        # 更新模板使用统计
        template.usage_count += 1
        template.last_used_at = datetime.now()
        
        return prompt
    
    def _parse_ai_response(self, content: str) -> Dict:
        """
        解析AI返回内容（三层解析策略）
        
        Args:
            content: AI返回的原始文本
            
        Returns:
            解析后的结果字典
        """
        if not content:
            raise GradingError("AI返回内容为空")
        
        # 方法1：直接JSON解析
        try:
            return json.loads(content.strip())
        except json.JSONDecodeError:
            pass
        
        # 方法2：提取{}之间的内容
        try:
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx + 1]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        
        # 方法3：正则表达式逐字段提取
        result = self._regex_extract(content)
        if result:
            return result
        
        raise GradingError("无法解析AI返回内容")
    
    def _regex_extract(self, content: str) -> Optional[Dict]:
        """使用正则表达式提取字段"""
        try:
            result = {}
            
            # 提取 is_correct
            correct_match = re.search(r'"is_correct"\s*:\s*(true|false|null)', content)
            if correct_match:
                value = correct_match.group(1)
                result['is_correct'] = {'true': True, 'false': False, 'null': None}[value]
            
            # 提取 confidence
            confidence_match = re.search(r'"confidence"\s*:\s*([0-9.]+)', content)
            if confidence_match:
                result['confidence'] = float(confidence_match.group(1))
            
            # 提取 score
            score_match = re.search(r'"score"\s*:\s*(\d+)', content)
            if score_match:
                result['score'] = int(score_match.group(1))
            
            # 提取 verification_points
            vp_match = re.search(r'"verification_points"\s*:\s*\[(.*?)\]', content, re.DOTALL)
            if vp_match:
                points_str = vp_match.group(1)
                result['verification_points'] = re.findall(r'"([^"]*)"', points_str)
            
            # 提取其他字段
            for field in ['error_type', 'error_details']:
                match = re.search(rf'"{field}"\s*:\s*"([^"]*)"', content)
                if match:
                    result[field] = match.group(1)
            
            # 提取 suggestions
            suggestions_match = re.search(r'"suggestions"\s*:\s*\[(.*?)\]', content, re.DOTALL)
            if suggestions_match:
                suggestions_str = suggestions_match.group(1)
                result['suggestions'] = re.findall(r'"([^"]*)"', suggestions_str)
            
            return result if result else None
            
        except Exception as e:
            return None
    
    def validate_result(self, result: Dict) -> Dict:
        """
        验证和清理AI返回结果
        
        Args:
            result: AI返回的原始结果
            
        Returns:
            清理后的结果
        """
        cleaned = {
            "is_correct": None,
            "confidence": 0.0,
            "score": 0,
            "verification_points": [],
            "error_type": "",
            "error_details": "",
            "suggestions": []
        }
        
        # 验证 is_correct
        if 'is_correct' in result and isinstance(result['is_correct'], (bool, type(None))):
            cleaned['is_correct'] = result['is_correct']
        
        # 验证 confidence (0.0-1.0)
        if 'confidence' in result:
            try:
                conf = float(result['confidence'])
                cleaned['confidence'] = max(0.0, min(1.0, conf))
            except:
                cleaned['confidence'] = 0.0
        
        # 验证 score (0-100)
        if 'score' in result:
            try:
                score = int(result['score'])
                cleaned['score'] = max(0, min(100, score))
            except:
                cleaned['score'] = 0
        
        # 验证数组字段
        if 'verification_points' in result and isinstance(result['verification_points'], list):
            cleaned['verification_points'] = [str(p)[:200] for p in result['verification_points']]
        
        if 'suggestions' in result and isinstance(result['suggestions'], list):
            cleaned['suggestions'] = [str(s)[:200] for s in result['suggestions']]
        
        # 验证字符串字段
        for field in ['error_type', 'error_details']:
            if field in result and result[field]:
                cleaned[field] = str(result[field])[:1000]
        
        # 置信度过低标记为无法确定
        if cleaned['confidence'] < float(Config.CONFIDENCE_THRESHOLD):
            cleaned['is_correct'] = None
            cleaned['score'] = 0
            if not cleaned['error_details']:
                cleaned['error_details'] = "AI判断置信度较低，建议查看标准答案后重新操作"
        
        return cleaned
```

### 6.3 发布管理服务 ⭐

```python
# app/services/publish_service.py
"""
发布管理服务
"""

from datetime import datetime
from app.models.experiment import Experiment
from app.models.experiment_step import ExperimentStep
from app.extensions import db
from app.utils.exceptions import PublishError

class PublishService:
    """实验发布服务"""
    
    @staticmethod
    def publish_experiment(experiment_id: int, user_id: int) -> Experiment:
        """
        发布实验
        
        Args:
            experiment_id: 实验ID
            user_id: 发布人ID
            
        Returns:
            更新后的实验对象
            
        Raises:
            PublishError: 发布失败
        """
        experiment = Experiment.query.get(experiment_id)
        
        if not experiment or experiment.is_deleted:
            raise PublishError("实验不存在")
        
        if experiment.status == 'active':
            raise PublishError("实验已经是发布状态")
        
        # 检查是否有步骤
        step_count = ExperimentStep.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).count()
        
        if step_count == 0:
            raise PublishError("实验必须至少包含1个步骤才能发布")
        
        # 检查步骤是否都有标准答案图片
        steps_without_image = ExperimentStep.query.filter_by(
            experiment_id=experiment_id,
            is_deleted=False
        ).filter(
            (ExperimentStep.standard_image_url == None) | 
            (ExperimentStep.standard_image_url == '')
        ).count()
        
        if steps_without_image > 0:
            raise PublishError(f"有{steps_without_image}个步骤缺少标准答案图片")
        
        # 更新状态
        experiment.status = 'active'
        experiment.published_at = datetime.now()
        experiment.published_by = user_id
        
        db.session.commit()
        
        return experiment
    
    @staticmethod
    def archive_experiment(experiment_id: int) -> Experiment:
        """归档实验（下架但不删除）"""
        experiment = Experiment.query.get(experiment_id)
        
        if not experiment or experiment.is_deleted:
            raise PublishError("实验不存在")
        
        if experiment.status != 'active':
            raise PublishError("只能归档已发布的实验")
        
        experiment.status = 'archived'
        db.session.commit()
        
        return experiment
    
    @staticmethod
    def activate_experiment(experiment_id: int) -> Experiment:
        """重新激活归档的实验"""
        experiment = Experiment.query.get(experiment_id)
        
        if not experiment or experiment.is_deleted:
            raise PublishError("实验不存在")
        
        if experiment.status != 'archived':
            raise PublishError("只能激活已归档的实验")
        
        experiment.status = 'active'
        db.session.commit()
        
        return experiment


# app/api/v1/teacher.py
"""教师端API - 发布管理部分"""

from flask import Blueprint
from app.services.publish_service import PublishService
from app.utils.decorators import require_auth
from app.utils.response import success_response, error_response
from app.utils.exceptions import PublishError

bp = Blueprint('teacher', __name__, url_prefix='/api/v1/teacher')

@bp.route('/experiments/<int:exp_id>/publish', methods=['POST'])
@require_auth(required_role='teacher')
def publish_experiment(exp_id):
    """发布实验"""
    user = request.current_user
    
    try:
        experiment = PublishService.publish_experiment(exp_id, user['user_id'])
        
        return success_response(
            data=experiment.to_dict(),
            message="实验已成功发布，学生现在可以看到此实验"
        )
    except PublishError as e:
        return error_response(str(e), code=422)
    except Exception as e:
        return error_response(f"发布失败: {str(e)}", code=500)

@bp.route('/experiments/<int:exp_id>/archive', methods=['POST'])
@require_auth(required_role='teacher')
def archive_experiment(exp_id):
    """归档实验"""
    try:
        experiment = PublishService.archive_experiment(exp_id)
        return success_response(
            data=experiment.to_dict(),
            message="实验已归档，学生将无法看到"
        )
    except PublishError as e:
        return error_response(str(e), code=422)

@bp.route('/experiments/<int:exp_id>/activate', methods=['POST'])
@require_auth(required_role='teacher')
def activate_experiment(exp_id):
    """重新激活实验"""
    try:
        experiment = PublishService.activate_experiment(exp_id)
        return success_response(
            data=experiment.to_dict(),
            message="实验已重新发布"
        )
    except PublishError as e:
        return error_response(str(e), code=422)
```

### 6.4 提交和批改流程 ⭐

```python
# app/services/submission_service.py
"""
提交服务 - 完整的提交和批改流程
"""

from datetime import datetime
from app.models.submission import UserSubmission
from app.models.experiment_step import ExperimentStep
from app.models.progress import UserProgress
from app.services.grading_service import GradingService
from app.extensions import db
from app.utils.exceptions import SubmissionError

class SubmissionService:
    """提交服务"""
    
    def __init__(self):
        self.grading_service = GradingService()
    
    def submit_and_grade(self, user_id: int, experiment_id: int, 
                        step_id: int, image_url: str) -> Dict:
        """
        提交作业并自动批改
        
        Args:
            user_id: 用户ID
            experiment_id: 实验ID
            step_id: 步骤ID
            image_url: 提交的图片URL
            
        Returns:
            包含批改结果的提交记录
        """
        # 1. 验证步骤
        step = ExperimentStep.query.get(step_id)
        if not step or step.is_deleted:
            raise SubmissionError("步骤不存在")
        
        if step.experiment_id != experiment_id:
            raise SubmissionError("步骤不属于该实验")
        
        # 2. 创建提交记录
        submission = UserSubmission(
            user_id=user_id,
            experiment_id=experiment_id,
            step_id=step_id,
            submitted_image_url=image_url,
            submitted_at=datetime.now()
        )
        
        db.session.add(submission)
        db.session.flush()  # 获取submission_id
        
        try:
            # 3. 执行AI批改
            step_info = {
                'step_type': step.step_type,
                'step_title': step.step_title,
                'requirements': step.requirements,
                'expected_result': step.expected_result
            }
            
            grading_result = self.grading_service.grade_submission(
                student_image_url=image_url,
                standard_image_url=step.standard_image_url,
                step_info=step_info,
                prompt_template_id=step.prompt_template_id
            )
            
            # 4. 保存批改结果
            submission.is_correct = grading_result['is_correct']
            submission.confidence = grading_result['confidence']
            submission.score = grading_result['score']
            submission.verification_points = json.dumps(
                grading_result['verification_points'], 
                ensure_ascii=False
            )
            submission.error_type = grading_result.get('error_type', '')
            submission.error_details = grading_result.get('error_details', '')
            submission.suggestions = json.dumps(
                grading_result.get('suggestions', []), 
                ensure_ascii=False
            )
            submission.graded_at = datetime.now()
            submission.grading_duration = grading_result.get('grading_duration', 0)
            submission.ai_raw_response = grading_result.get('ai_raw_response', '')
            
            # 5. 更新进度
            self._update_progress(user_id, experiment_id, step.step_order, 
                                 submission.is_correct)
            
            db.session.commit()
            
            return {
                'submission_id': submission.submission_id,
                'grading_result': {
                    'is_correct': submission.is_correct,
                    'confidence': float(submission.confidence) if submission.confidence else 0,
                    'score': submission.score,
                    'verification_points': json.loads(submission.verification_points) if submission.verification_points else [],
                    'error_type': submission.error_type,
                    'error_details': submission.error_details,
                    'suggestions': json.loads(submission.suggestions) if submission.suggestions else []
                },
                'submitted_at': submission.submitted_at.isoformat(),
                'graded_at': submission.graded_at.isoformat(),
                'grading_duration': submission.grading_duration
            }
            
        except Exception as e:
            db.session.rollback()
            raise SubmissionError(f"批改失败: {str(e)}")
    
    def _update_progress(self, user_id: int, experiment_id: int, 
                        step_order: int, is_correct: bool):
        """更新用户进度"""
        progress = UserProgress.query.filter_by(
            user_id=user_id,
            experiment_id=experiment_id
        ).first()
        
        if not progress:
            # 创建新进度
            total_steps = ExperimentStep.query.filter_by(
                experiment_id=experiment_id,
                is_deleted=False
            ).count()
            
            progress = UserProgress(
                user_id=user_id,
                experiment_id=experiment_id,
                current_step_order=step_order,
                total_steps=total_steps,
                started_at=datetime.now(),
                status='in_progress'
            )
            db.session.add(progress)
        
        # 更新统计
        progress.total_attempts += 1
        progress.last_active_at = datetime.now()
        
        if is_correct:
            # 统计已完成的步骤数
            completed_steps = db.session.query(
                db.func.count(db.distinct(UserSubmission.step_id))
            ).filter(
                UserSubmission.user_id == user_id,
                UserSubmission.experiment_id == experiment_id,
                UserSubmission.is_correct == True
            ).scalar()
            
            progress.completed_steps = completed_steps
            
            # 检查是否完成
            if completed_steps >= progress.total_steps:
                progress.status = 'completed'
                if not progress.completed_at:
                    progress.completed_at = datetime.now()
```

---

## 7. 部署方案

### 7.1 Docker Compose完整配置

```yaml
# docker-compose.yml
version: '3.8'

services:
  # MySQL数据库
  mysql:
    image: mysql:8.0
    container_name: excel-training-mysql
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    volumes:
      - mysql_data:/var/lib/mysql
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "3306:3306"
    networks:
      - excel-training-net
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis缓存
  redis:
    image: redis:7.0-alpine
    container_name: excel-training-redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    networks:
      - excel-training-net
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # 后端API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: excel-training-backend
    env_file:
      - ./backend/.env
    environment:
      - DATABASE_URL=mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@mysql:3306/${MYSQL_DATABASE}
      - REDIS_URL=redis://redis:6379/0
    ports:
      - "5000:5000"
    depends_on:
      mysql:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - excel-training-net
    volumes:
      - ./backend/logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # 前端
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - VITE_API_BASE_URL=${VITE_API_BASE_URL}
    container_name: excel-training-frontend
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    networks:
      - excel-training-net
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
    restart: unless-stopped

volumes:
  mysql_data:
  redis_data:

networks:
  excel-training-net:
    driver: bridge
```

### 7.2 环境变量配置

```bash
# .env
# MySQL配置
MYSQL_ROOT_PASSWORD=your_strong_root_password
MYSQL_DATABASE=excel_training
MYSQL_USER=excel_user
MYSQL_PASSWORD=your_strong_password

# 后端API URL
VITE_API_BASE_URL=https://api.your-domain.com

# 火山引擎配置
ARK_API_KEY=your_ark_api_key
ARK_MODEL_ENDPOINT=ep-20250725094825-n4mmk

VOLC_ACCESSKEY=your_volc_access_key
VOLC_SECRETKEY=your_volc_secret_key
TOS_ENDPOINT=tos-cn-beijing.volces.com
TOS_REGION=cn-beijing
TOS_BUCKET=excel-training

# JWT配置
JWT_SECRET_KEY=your_jwt_secret_key
JWT_PUBLIC_KEY_URL=https://teacheronhand.com/.well-known/jwks.json

# 应用配置
FLASK_ENV=production
LOG_LEVEL=INFO
```

### 7.3 部署步骤

```bash
# 1. 克隆代码
git clone <repository-url>
cd excel-training

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入实际配置

# 3. 启动服务
docker-compose up -d

# 4. 初始化数据库
docker-compose exec backend python scripts/init_db.py

# 5. 填充默认数据（可选）
docker-compose exec backend python scripts/seed_data.py

# 6. 查看日志
docker-compose logs -f backend

# 7. 检查服务状态
docker-compose ps
```

---

## 8. 开发规范

### 8.1 代码规范

#### Python代码规范
- 遵循 PEP 8
- 使用类型注解
- 文档字符串使用Google风格
- 最大行长120字符

#### Vue代码规范
- 遵循Vue 3 Style Guide
- 使用Composition API
- 组件命名：PascalCase
- 使用`<script setup>`语法

### 8.2 Git提交规范

```
feat: 新功能
fix: 修复bug
docs: 文档更新
style: 代码格式调整
refactor: 重构
test: 测试相关
chore: 构建/工具链相关

示例:
feat: 添加实验发布功能
fix: 修复图片上传失败的问题
docs: 更新API文档
```

### 8.3 测试要求

- 单元测试覆盖率 > 80%
- 核心功能必须有集成测试
- API接口必须有测试用例

### 8.4 安全要求

- 所有用户输入必须验证
- 所有SQL使用参数化查询
- 文件上传必须检查类型和大小
- API必须有权限控制
- 密码必须加密存储
- 敏感数据不打印到日志

---

## 9. 开发检查清单

### 后端开发检查清单

- [ ] 配置文件已完成（config.py）
- [ ] 数据库模型已创建（models/）
- [ ] 数据库迁移脚本已创建
- [ ] 文件上传服务已实现（只使用URL）
- [ ] AI批改服务已实现（使用可配置提示词）
- [ ] 发布管理服务已实现
- [ ] 所有API接口已实现
- [ ] JWT认证中间件已实现
- [ ] 权限验证装饰器已实现
- [ ] 统一响应格式已实现
- [ ] 异常处理已实现
- [ ] 日志记录已实现
- [ ] 单元测试已编写
- [ ] API文档已生成（Swagger）

### 前端开发检查清单

- [ ] 项目结构已搭建
- [ ] Axios配置已完成（拦截器）
- [ ] Pinia状态管理已实现
- [ ] 路由配置已完成（包含守卫）
- [ ] 认证流程已实现（JWT）
- [ ] 图片上传组件已实现（先上传到TOS获取URL）
- [ ] 实验列表页面已实现（学生只看已发布）
- [ ] 实验编辑页面已实现（教师）
- [ ] 发布管理功能已实现（教师）
- [ ] 步骤编辑页面已实现（教师）
- [ ] 提示词管理页面已实现（教师）
- [ ] 练习页面已实现（学生）
- [ ] 批改结果展示已实现
- [ ] 响应式设计已完成
- [ ] 错误处理已完善

### 部署检查清单

- [ ] Docker镜像已构建
- [ ] Docker Compose配置已完成
- [ ] 环境变量已配置
- [ ] 数据库已初始化
- [ ] TOS配置已验证
- [ ] AI服务已测试
- [ ] HTTPS证书已配置
- [ ] Nginx配置已优化
- [ ] 日志收集已配置
- [ ] 监控告警已配置
- [ ] 备份策略已制定

---

## 10. 附录

### 10.1 常见问题

**Q: 如何处理图片上传？**
A: 前端先调用`/api/v1/files/upload`上传到TOS获取URL，然后使用URL提交表单。不要传输base64。

**Q: 如何配置提示词？**
A: 在教师后台的"提示词管理"中编辑，支持变量替换如`{step_type}`。

**Q: 实验创建后学生为什么看不到？**
A: 新创建的实验默认是draft状态，需要点击"发布"按钮才能对学生可见。

**Q: 如何修改AI返回格式？**
A: 修改`ai_prompt_templates`表中的`expected_format`字段，JSON结构固定但内容动态。

### 10.2 参考资料

- [Flask官方文档](https://flask.palletsprojects.com/)
- [Vue 3官方文档](https://vuejs.org/)
- [火山引擎TOS文档](https://www.volcengine.com/docs/6349)
- [火山引擎ARK文档](https://www.volcengine.com/docs/82379)
- [JWT标准RFC 7519](https://tools.ietf.org/html/rfc7519)

### 10.3 联系方式

如有疑问，请联系项目负责人。

---

**文档版本**: v2.0  
**最后更新**: 2025年1月21日  
**状态**: ✅ 可用于开发

---

## 总结

这份文档涵盖了系统改进的所有关键点：

✅ **发布机制** - 草稿/发布/归档状态管理  
✅ **URL存储** - 完全使用TOS URL，不用base64  
✅ **提示词配置** - 数据库存储，支持动态编辑  
✅ **AI返回格式** - JSON结构固定，内容动态  
✅ **完整实现** - 数据库、API、服务层、前端都有详细代码  
✅ **部署方案** - Docker完整配置  

AI开发助手或开发人员可以直接根据这份文档开始工作！
