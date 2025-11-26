import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    redirect: '/student/experiments'
  },
  {
    path: '/student',
    name: 'Student',
    component: () => import('@/views/student/Layout.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
    children: [
      {
        path: 'experiments',
        name: 'StudentExperiments',
        component: () => import('@/views/student/Experiments.vue')
      },
      {
        path: 'experiment/:id',
        name: 'ExperimentDetail',
        component: () => import('@/views/student/ExperimentDetail.vue')
      },
      {
        path: 'practice/:expId/:stepId',
        name: 'Practice',
        component: () => import('@/views/student/Practice.vue')
      }
    ]
  },
  {
    path: '/teacher',
    name: 'Teacher',
    component: () => import('@/views/teacher/Layout.vue'),
    meta: { requiresAuth: true, roles: ['teacher', 'admin'] },
    children: [
      {
        path: 'experiments',
        name: 'TeacherExperiments',
        component: () => import('@/views/teacher/Experiments.vue')
      },
      {
        path: 'experiment/create',
        name: 'CreateExperiment',
        component: () => import('@/views/teacher/ExperimentEdit.vue')
      },
      {
        path: 'experiment/:id/edit',
        name: 'EditExperiment',
        component: () => import('@/views/teacher/ExperimentEdit.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 需要认证的路由
  if (to.meta.requiresAuth !== false) {
    if (!userStore.isLoggedIn) {
      next('/login')
      return
    }
    
    // 角色检查
    if (to.meta.roles && !to.meta.roles.includes(userStore.user.role)) {
      next('/')
      return
    }
  }
  
  // 已登录用户访问登录页，重定向到首页
  if (to.path === '/login' && userStore.isLoggedIn) {
    if (userStore.isStudent) {
      next('/student/experiments')
    } else {
      next('/teacher/experiments')
    }
    return
  }
  
  next()
})

export default router
