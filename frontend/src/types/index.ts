// ==================== 基础响应类型 ====================
export interface ApiResponse<T = any> {
  success: boolean;
  data: T;
  message?: string;
}

export interface PaginatedResponse<T> {
  success: boolean;
  data: {
    items: T[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  message?: string;
}

// ==================== 用户相关 ====================
export interface User {
  user_id: number;
  username: string;
  role: 'admin' | 'teacher' | 'student';
  real_name?: string;
  email?: string;
  phone?: string;
  org_id?: number;
  status: string;
  created_at?: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  token: string;
  user: User;
}

// ==================== 组织相关 ====================
export interface Organization {
  org_id: number;
  org_name: string;
  org_type: string;
  description?: string;
  created_at?: string;
}

// ==================== 实验相关 ====================
export interface Experiment {
  experiment_id: number;
  experiment_name: string;
  description?: string;
  difficulty: '初级' | '中级' | '高级';
  estimated_time?: number;
  data_file_url?: string;
  status: 'draft' | 'active' | 'archived';
  created_by?: number;
  created_at?: string;
  published_at?: string;
  updated_at?: string;
}

// 实验步骤
export interface ExperimentStep {
  step_id: number;
  experiment_id: number;
  step_order: number;
  step_type: string;
  step_title: string;
  requirements: string;
  expected_result?: string;
  standard_image_url?: string;
  video_url?: string;
  video_title?: string;
  created_at?: string;
}

// 学生端实验数据（包含步骤和进度）
export interface StudentExperimentDetail extends Experiment {
  steps: ExperimentStep[];
  progress: UserProgress;
}

// 创建实验请求
export interface CreateExperimentRequest {
  experiment_name: string;
  description?: string;
  difficulty?: '初级' | '中级' | '高级';
  estimated_time?: number;
  data_file_url?: string;
}

// 创建步骤请求
export interface CreateStepRequest {
  step_type: string;
  step_title: string;
  requirements: string;
  expected_result?: string;
  standard_image_url?: string;
  video_url?: string;
  video_title?: string;
}

// ==================== 进度相关 ====================
export interface UserProgress {
  progress_id?: number;
  user_id?: number;
  experiment_id?: number;
  status: 'not_started' | 'in_progress' | 'completed';
  current_step_order: number;
  completed_steps: number;
  total_steps: number;
  total_score: number;
  completion_rate: number;
  started_at?: string;
  completed_at?: string;
  last_active_at?: string;
}

// ==================== 提交相关 ====================
export interface SubmitRequest {
  experiment_id: number;
  step_id: number;
  image_url: string;
}

export interface Submission {
  submission_id: number;
  user_id: number;
  experiment_id: number;
  step_id: number;
  image_url: string;
  is_correct?: boolean;
  score?: number;
  grading_result?: GradingResult;
  submitted_at: string;
}

// AI批改结果
export interface GradingResult {
  is_correct: boolean | null;
  confidence: number;
  score: number;
  verification_points?: string[];
  error_type?: string;
  error_details?: string;
  suggestions?: string[];
}

// ==================== 统计相关 ====================
export interface SystemOverview {
  experiments: {
    total: number;
    active: number;
    draft: number;
  };
  students: {
    total: number;
    active_today: number;
  };
  submissions: {
    total: number;
    today: number;
    this_week: number;
    success_rate: number;
  };
}

export interface OverviewData {
  experiments: {
    total: number;
    active: number;
    draft: number;
  };
  students: {
    total: number;
    active_today: number;
  };
  submissions: {
    total: number;
    today: number;
    this_week: number;
    success_rate: number;
  };
}

export interface LeaderboardItem {
  rank: number;
  user_id: number;
  username: string;
  real_name?: string;
  total_score: number;
  completed_experiments: number;
  avg_score: number;
}

// ==================== 文件上传 ====================
export interface UploadResponse {
  url: string;
  tos_key: string;
}

export interface FileUploadResponse {
  url: string;
  tos_key: string;
}

// ==================== 分页参数 ====================
export interface PaginationParams {
  page?: number;
  page_size?: number;
}

// ==================== Hooks返回类型 ====================
export interface UseExperimentListReturn {
  experiments: Experiment[];
  total: number;
  loading: boolean;
  page: number;
  pageSize: number;
  setPage: (page: number) => void;
  setPageSize: (size: number) => void;
  loadExperiments: () => void;
}

export interface PaginatedData<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}