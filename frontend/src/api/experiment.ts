import request from '../utils/request';
import {
  ApiResponse,
  PaginatedResponse,
  Experiment,
  ExperimentStep,
  CreateExperimentRequest,
  CreateStepRequest,
} from '../types';

// 获取实验列表
export const getExperiments = (params: {
  page?: number;
  page_size?: number;
  status?: string;
}) => {
  return request.get<any, PaginatedResponse<Experiment>>('/teacher/experiments', { params });
};

// 获取实验详情
export const getExperimentDetail = (expId: number) => {
  return request.get<any, ApiResponse<Experiment>>(`/teacher/experiments/${expId}`);
};

// 创建实验
export const createExperiment = (data: CreateExperimentRequest) => {
  return request.post<any, ApiResponse<Experiment>>('/teacher/experiments', data);
};

// 更新实验
export const updateExperiment = (expId: number, data: Partial<CreateExperimentRequest>) => {
  return request.put<any, ApiResponse<Experiment>>(`/teacher/experiments/${expId}`, data);
};

// 删除实验
export const deleteExperiment = (expId: number) => {
  return request.delete<any, ApiResponse<any>>(`/teacher/experiments/${expId}`);
};

// 发布实验
export const publishExperiment = (expId: number) => {
  return request.post<any, ApiResponse<any>>(`/teacher/experiments/${expId}/publish`);
};

// 归档实验
export const archiveExperiment = (expId: number) => {
  return request.post<any, ApiResponse<any>>(`/teacher/experiments/${expId}/archive`);
};

// 获取实验步骤列表
export const getExperimentSteps = (expId: number) => {
  return request.get<any, ApiResponse<ExperimentStep[]>>(`/teacher/experiments/${expId}/steps`);
};

// 添加步骤
export const addStep = (expId: number, data: CreateStepRequest) => {
  return request.post<any, ApiResponse<ExperimentStep>>(`/teacher/experiments/${expId}/steps`, data);
};

// 更新步骤
export const updateStep = (stepId: number, data: Partial<CreateStepRequest>) => {
  return request.put<any, ApiResponse<ExperimentStep>>(`/teacher/steps/${stepId}`, data);
};

// 删除步骤
export const deleteStep = (stepId: number) => {
  return request.delete<any, ApiResponse<any>>(`/teacher/steps/${stepId}`);
};