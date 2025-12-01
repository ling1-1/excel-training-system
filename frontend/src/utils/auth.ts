import { User } from '@/types';

// 保存用户信息
export const saveUser = (user: User, token: string) => {
  localStorage.setItem('user', JSON.stringify(user));
  localStorage.setItem('token', token);
};

// 获取用户信息
export const getUser = (): User | null => {
  const userStr = localStorage.getItem('user');
  if (!userStr) return null;

  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
};

// 获取Token
export const getToken = (): string | null => {
  return localStorage.getItem('token');
};

// 清除用户信息
export const clearUser = () => {
  localStorage.removeItem('user');
  localStorage.removeItem('token');
};

// 检查是否登录
export const isAuthenticated = (): boolean => {
  return !!getToken();
};

// 检查用户角色
export const hasRole = (requiredRole: string | string[]): boolean => {
  const user = getUser();
  if (!user) return false;

  const roles = Array.isArray(requiredRole) ? requiredRole : [requiredRole];
  return roles.includes(user.role);
};