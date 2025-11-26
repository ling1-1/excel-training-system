import { defineStore } from 'pinia'
import { authAPI } from '@/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || '{}')
  }),
  
  getters: {
    isLoggedIn: (state) => !!state.token,
    isStudent: (state) => state.user.role === 'student',
    isTeacher: (state) => state.user.role === 'teacher',
    isAdmin: (state) => state.user.role === 'admin'
  },
  
  actions: {
    // 登录
    async login(credentials) {
      try {
        const data = await authAPI.login(credentials)
        
        this.token = data.token
        this.user = data.user
        
        // 保存到本地
        localStorage.setItem('token', data.token)
        localStorage.setItem('user', JSON.stringify(data.user))
        
        return data
      } catch (error) {
        throw error
      }
    },
    
    // 退出登录
    logout() {
      this.token = ''
      this.user = {}
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
    
    // 刷新用户信息
    async refreshUserInfo() {
      try {
        const user = await authAPI.getCurrentUser()
        this.user = user
        localStorage.setItem('user', JSON.stringify(user))
        return user
      } catch (error) {
        throw error
      }
    }
  }
})
