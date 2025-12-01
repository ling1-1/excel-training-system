import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';
import 'dayjs/locale/zh-cn';

dayjs.extend(relativeTime);
dayjs.locale('zh-cn');

// 格式化日期时间
export const formatDateTime = (date: string | Date, format: string = 'YYYY-MM-DD HH:mm:ss') => {
  if (!date) return '-';
  return dayjs(date).format(format);
};

// 格式化日期
export const formatDate = (date: string | Date) => {
  return formatDateTime(date, 'YYYY-MM-DD');
};

// 格式化时间
export const formatTime = (date: string | Date) => {
  return formatDateTime(date, 'HH:mm:ss');
};

// 相对时间
export const formatRelativeTime = (date: string | Date) => {
  if (!date) return '-';
  return dayjs(date).fromNow();
};

// 格式化文件大小
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B';

  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));

  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
};

// 格式化百分比
export const formatPercent = (value: number, decimals: number = 1): string => {
  return `${value.toFixed(decimals)}%`;
};

// 格式化分数
export const formatScore = (score?: number): string => {
  if (score === undefined || score === null) return '-';
  return `${score}分`;
};