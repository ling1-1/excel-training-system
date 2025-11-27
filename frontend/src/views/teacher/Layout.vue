<template>
  <div class="teacher-layout">
    <!-- 顶部导航 -->
    <el-header class="header">
      <div class="logo">
        <el-icon><DataAnalysis /></el-icon>
        <span>Excel实训系统 - 教师端</span>
      </div>
      
      <div class="nav-menu">
        <el-menu
          mode="horizontal"
          :default-active="activeMenu"
          :ellipsis="false"
          router
        >
          <el-menu-item index="/teacher/experiments">
            <el-icon><Document /></el-icon>
            <span>实验管理</span>
          </el-menu-item>
        </el-menu>
      </div>
      
      <div class="user-info">
        <el-dropdown @command="handleCommand">
          <span class="user-dropdown">
            <el-avatar :size="32" :icon="UserFilled" />
            <span class="username">{{ userStore.user.username || '教师' }}</span>
            <el-tag size="small" type="warning" style="margin-left: 8px">
              {{ userStore.user.role === 'admin' ? '管理员' : '教师' }}
            </el-tag>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人信息</el-dropdown-item>
              <el-dropdown-item command="student" v-if="userStore.isAdmin">
                切换到学生视角
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    
    <!-- 主内容区 -->
    <el-main class="main-content">
      <router-view />
    </el-main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  DataAnalysis,
  Document,
  UserFilled,
  ArrowDown
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const handleCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        type: 'warning'
      })
      userStore.logout()
      router.push('/login')
      ElMessage.success('已退出登录')
    } catch {
      // 取消
    }
  } else if (command === 'profile') {
    ElMessage.info('个人信息功能开发中')
  } else if (command === 'student') {
    router.push('/student/experiments')
  }
}
</script>

<style scoped lang="scss">
.teacher-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  
  .header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #1a1a2e;
    padding: 0 20px;
    height: 60px;
    
    .logo {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 18px;
      font-weight: 600;
      color: #409eff;
      
      .el-icon {
        font-size: 24px;
      }
    }
    
    .nav-menu {
      flex: 1;
      margin-left: 40px;
      
      .el-menu {
        border-bottom: none;
        background: transparent;
        
        .el-menu-item {
          color: #ccc;
          
          &:hover,
          &.is-active {
            background: rgba(64, 158, 255, 0.2);
            color: #409eff;
          }
        }
      }
    }
    
    .user-info {
      .user-dropdown {
        display: flex;
        align-items: center;
        gap: 8px;
        cursor: pointer;
        
        .username {
          color: white;
        }
        
        .el-icon {
          color: white;
        }
      }
    }
  }
  
  .main-content {
    flex: 1;
    background: #f5f7fa;
    padding: 20px;
  }
}
</style>
