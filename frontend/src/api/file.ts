import request from '../utils/request';
import { ApiResponse, FileUploadResponse } from '../types';
import { message } from 'antd';

// 文件上传
export const uploadFile = (file: File, folder: string = 'uploads') => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('folder', folder);

  return request.post<any, ApiResponse<FileUploadResponse>>('/files/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
};

// 上传图片
export const uploadImage = (file: File) => {
  // 验证文件类型
  const isImage = file.type.startsWith('image/');
  if (!isImage) {
    message.error('只能上传图片文件！');
    return Promise.reject(new Error('只能上传图片文件'));
  }

  // 验证文件大小（最大5MB）
  const isLt5M = file.size / 1024 / 1024 < 5;
  if (!isLt5M) {
    message.error('图片大小不能超过 5MB！');
    return Promise.reject(new Error('图片大小不能超过 5MB'));
  }

  return uploadFile(file, 'images');
};

// 上传视频
export const uploadVideo = (file: File) => {
  // 验证文件类型
  const isVideo = file.type.startsWith('video/');
  if (!isVideo) {
    message.error('只能上传视频文件！');
    return Promise.reject(new Error('只能上传视频文件'));
  }

  // 验证文件大小（最大50MB）
  const isLt50M = file.size / 1024 / 1024 < 50;
  if (!isLt50M) {
    message.error('视频大小不能超过 50MB！');
    return Promise.reject(new Error('视频大小不能超过 50MB'));
  }

  return uploadFile(file, 'videos');
};

// 上传Excel文件
export const uploadExcel = (file: File) => {
  // 验证文件类型
  const isExcel =
    file.type === 'application/vnd.ms-excel' ||
    file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
    file.name.endsWith('.xls') ||
    file.name.endsWith('.xlsx');

  if (!isExcel) {
    message.error('只能上传 Excel 文件！');
    return Promise.reject(new Error('只能上传 Excel 文件'));
  }

  // 验证文件大小（最大10MB）
  const isLt10M = file.size / 1024 / 1024 < 10;
  if (!isLt10M) {
    message.error('Excel 文件大小不能超过 10MB！');
    return Promise.reject(new Error('Excel 文件大小不能超过 10MB'));
  }

  return uploadFile(file, 'data');
};