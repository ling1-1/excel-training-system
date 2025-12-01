import request from '@/utils/request';
import { ApiResponse, LoginRequest, LoginResponse, User } from '@/types';

// 登录
export const login = (data: LoginRequest) => {
  return request.post<any, ApiResponse<LoginResponse>>('/auth/login', data);
};

// 获取当前用户信息
export const getCurrentUser = () => {
  return request.get<any, ApiResponse<User>>('/auth/user');
};

// 刷新Token
export const refreshToken = () => {
  return request.post<any, ApiResponse<{ token: string }>>('/auth/refresh');
};