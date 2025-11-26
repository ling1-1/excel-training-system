-- =====================================================
-- 1. 用户表
-- =====================================================
DROP TABLE IF EXISTS users;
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
DROP TABLE IF EXISTS organizations;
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
-- 9. AI提示词模板表 ⭐ 调整到此处（先于实验步骤表创建）
-- =====================================================
DROP TABLE IF EXISTS ai_prompt_templates;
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
-- 3. 实验表 ⭐ 重点：增加发布状态
-- =====================================================
DROP TABLE IF EXISTS experiments;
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
DROP TABLE IF EXISTS experiment_objectives;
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
DROP TABLE IF EXISTS experiment_steps;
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
DROP TABLE IF EXISTS experiment_step_images;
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
DROP TABLE IF EXISTS user_submissions;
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
DROP TABLE IF EXISTS user_progress;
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
-- 10. 系统配置表
-- =====================================================
DROP TABLE IF EXISTS system_config;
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

-- =====================================================
-- 为高频查询添加组合索引
-- =====================================================
CREATE INDEX idx_submission_user_exp_step
ON user_submissions(user_id, experiment_id, step_id);

CREATE INDEX idx_submission_correct_score
ON user_submissions(is_correct, score, experiment_id);

CREATE INDEX idx_progress_status_user
ON user_progress(status, user_id);

CREATE INDEX idx_experiment_status_published
ON experiments(status, published_at);