import request from '../utils/request';
import { ApiResponse, OverviewData, LeaderboardItem } from '../types';

// 获取系统概览
export const getOverview = () => {
  return request.get<any, ApiResponse<OverviewData>>('/statistics/overview');
};

// 获取排行榜
export const getLeaderboard = (params?: { limit?: number; time_range?: string }) => {
  return request.get<any, ApiResponse<LeaderboardItem[]>>('/statistics/leaderboard', { params });
};

// 获取实验统计
export const getExperimentStats = (expId: number) => {
  return request.get<any, ApiResponse<any>>(`/statistics/experiment/${expId}`);
};

// 获取学生统计
export const getStudentStats = (userId: number) => {
  return request.get<any, ApiResponse<any>>(`/statistics/student/${userId}`);
};