import request from '@/utils/request'

// ============ 认证相关 ============
export const authAPI = {
  // 登录
  login(data) {
    return request({
      url: '/v1/auth/login',
      method: 'post',
      data
    })
  },
  
  // 获取当前用户信息
  getCurrentUser() {
    return request({
      url: '/v1/auth/user',
      method: 'get'
    })
  },
  
  // 刷新token
  refreshToken() {
    return request({
      url: '/v1/auth/refresh',
      method: 'post'
    })
  }
}

// ============ 文件上传 ============
export const fileAPI = {
  // 上传文件
  upload(file, folder = 'uploads') {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('folder', folder)
    
    return request({
      url: '/v1/files/upload',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}

// ============ 学生端API ============
export const studentAPI = {
  // 获取实验列表
  getExperiments(params) {
    return request({
      url: '/v1/student/experiments',
      method: 'get',
      params
    })
  },
  
  // 获取实验详情
  getExperimentDetail(id) {
    return request({
      url: `/v1/student/experiments/${id}`,
      method: 'get'
    })
  },
  
  // 提交作业
  submitWork(data) {
    return request({
      url: '/v1/student/submissions',
      method: 'post',
      data
    })
  },
  
  // 获取进度
  getProgress(expId) {
    return request({
      url: `/v1/student/progress/${expId}`,
      method: 'get'
    })
  },
  
  // 获取提交历史
  getSubmissionHistory(stepId, limit = 10) {
    return request({
      url: `/v1/student/submissions/${stepId}/history`,
      method: 'get',
      params: { limit }
    })
  }
}

// ============ 教师端API ============
export const teacherAPI = {
  // 创建实验
  createExperiment(data) {
    return request({
      url: '/v1/teacher/experiments',
      method: 'post',
      data
    })
  },
  
  // 获取我的实验列表
  getMyExperiments(params) {
    return request({
      url: '/v1/teacher/experiments',
      method: 'get',
      params
    })
  },
  
  // 发布实验
  publishExperiment(id) {
    return request({
      url: `/v1/teacher/experiments/${id}/publish`,
      method: 'post'
    })
  },
  
  // 归档实验
  archiveExperiment(id) {
    return request({
      url: `/v1/teacher/experiments/${id}/archive`,
      method: 'post'
    })
  },
  
  // 添加步骤
  addStep(expId, data) {
    return request({
      url: `/v1/teacher/experiments/${expId}/steps`,
      method: 'post',
      data
    })
  },
  
  // 更新步骤
  updateStep(stepId, data) {
    return request({
      url: `/v1/teacher/steps/${stepId}`,
      method: 'put',
      data
    })
  },
  
  // 删除步骤
  deleteStep(stepId) {
    return request({
      url: `/v1/teacher/steps/${stepId}`,
      method: 'delete'
    })
  }
}

// ============ 提示词管理 ============
export const promptAPI = {
  // 获取提示词列表
  getTemplates(params) {
    return request({
      url: '/v1/prompts',
      method: 'get',
      params
    })
  },
  
  // 获取提示词详情
  getTemplate(id) {
    return request({
      url: `/v1/prompts/${id}`,
      method: 'get'
    })
  },
  
  // 创建提示词
  createTemplate(data) {
    return request({
      url: '/v1/prompts',
      method: 'post',
      data
    })
  },
  
  // 更新提示词
  updateTemplate(id, data) {
    return request({
      url: `/v1/prompts/${id}`,
      method: 'put',
      data
    })
  },
  
  // 测试提示词
  testTemplate(id, data) {
    return request({
      url: `/v1/prompts/${id}/test`,
      method: 'post',
      data
    })
  }
}
