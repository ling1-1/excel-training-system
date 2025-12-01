import request from '../utils/request';
import {
  ApiResponse,
  PaginatedResponse,
  Experiment,
  StudentExperimentDetail,
  Submission,
  UserProgress,
  SubmitRequest,
} from '../types';

// 获取已发布的实验列表
export const getPublishedExperiments = (params: {
  page?: number;
  page_size?: number;
  difficulty?: string;
}) => {
  return request.get<any, PaginatedResponse<Experiment>>('/student/experiments', { params });
};

// 获取实验详情（包含步骤和进度）
export const getExperimentDetail = (expId: number) => {
  return request.get<any, ApiResponse<StudentExperimentDetail>>(`/student/experiments/${expId}`);
};

// 提交作业
export const submitWork = (data: SubmitRequest) => {
  return request.post<any, ApiResponse<{
    submission_id: number;
    grading_result: any;
  }>>('/student/submissions', data);
};

// 获取实验进度
export const getProgress = (expId: number) => {
  return request.get<any, ApiResponse<UserProgress>>(`/student/progress/${expId}`);
};

// 获取提交历史
export const getSubmissionHistory = (stepId: number, limit: number = 10) => {
  return request.get<any, ApiResponse<{
    submissions: Submission[];
  }>>(`/student/submissions/${stepId}/history`, { params: { limit } });
};