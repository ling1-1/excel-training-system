import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { isAuthenticated, hasRole } from '@/utils/auth';

// 布局
import MainLayout from '@/components/Layout/MainLayout';

// 页面
import Login from '@/pages/Login';
import TeacherDashboard from '@/pages/Teacher/Dashboard';
import TeacherExperimentList from '@/pages/Teacher/ExperimentList';
import TeacherExperimentEdit from '@/pages/Teacher/ExperimentEdit';
import StudentDashboard from '@/pages/Student/Dashboard';
import StudentExperimentList from '@/pages/Student/ExperimentList';
import StudentExperimentDetail from '@/pages/Student/ExperimentDetail';

// 路由守卫组件
interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRole?: string[];
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredRole
}) => {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && !hasRole(requiredRole)) {
    return <Navigate to="/403" replace />;
  }

  return <>{children}</>;
};

const AppRouter: React.FC = () => {
  return (
    <Routes>
      {/* 登录页 */}
      <Route path="/login" element={<Login />} />

      {/* 教师端路由 */}
      <Route
        path="/teacher"
        element={
          <ProtectedRoute requiredRole={['teacher', 'admin']}>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<TeacherDashboard />} />
        <Route path="experiments" element={<TeacherExperimentList />} />
        <Route path="experiments/create" element={<TeacherExperimentEdit />} />
        <Route path="experiments/:id" element={<TeacherExperimentEdit />} />
        <Route path="experiments/:id/edit" element={<TeacherExperimentEdit />} />
        <Route path="statistics" element={<div>统计页面</div>} />
      </Route>

      {/* 学生端路由 */}
      <Route
        path="/student"
        element={
          <ProtectedRoute requiredRole={['student']}>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route path="dashboard" element={<StudentDashboard />} />
        <Route path="experiments" element={<StudentExperimentList />} />
        <Route path="experiments/:id" element={<StudentExperimentDetail />} />
      </Route>

      {/* 默认路由 */}
      <Route path="/" element={<Navigate to="/login" replace />} />

      {/* 403页面 */}
      <Route path="/403" element={<div>无权限访问</div>} />

      {/* 404页面 */}
      <Route path="*" element={<div>页面不存在</div>} />
    </Routes>
  );
};

export default AppRouter;