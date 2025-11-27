<template>
  <div class="experiment-detail" v-loading="loading">
    <el-page-header @back="goBack" class="page-header">
      <template #content>
        <span class="page-title">{{ experiment?.experiment_name }}</span>
      </template>
      <template #extra>
        <el-tag :type="getDifficultyType(experiment?.difficulty)">
          {{ experiment?.difficulty }}
        </el-tag>
      </template>
    </el-page-header>
    
    <!-- 实验信息 -->
    <el-card class="info-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><InfoFilled /></el-icon>
          <span>实验信息</span>
        </div>
      </template>
      
      <el-descriptions :column="2" border>
        <el-descriptions-item label="实验名称">
          {{ experiment?.experiment_name }}
        </el-descriptions-item>
        <el-descriptions-item label="难度级别">
          {{ experiment?.difficulty }}
        </el-descriptions-item>
        <el-descriptions-item label="预计时间">
          {{ experiment?.estimated_time || 30 }} 分钟
        </el-descriptions-item>
        <el-descriptions-item label="步骤数量">
          {{ experiment?.steps?.length || 0 }} 个
        </el-descriptions-item>
        <el-descriptions-item label="实验描述" :span="2">
          {{ experiment?.description || '暂无描述' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
    
    <!-- 学习进度 -->
    <el-card class="progress-card" shadow="never" v-if="progress">
      <template #header>
        <div class="card-header">
          <el-icon><TrendCharts /></el-icon>
          <span>学习进度</span>
        </div>
      </template>
      
      <div class="progress-info">
        <el-progress
          :percentage="progress.completion_rate || 0"
          :stroke-width="20"
          :color="getProgressColor(progress.completion_rate)"
        >
          <span class="progress-text">
            {{ progress.completed_steps || 0 }} / {{ progress.total_steps || 0 }} 步骤
          </span>
        </el-progress>
        
        <div class="progress-stats">
          <div class="stat-item">
            <span class="label">总得分</span>
            <span class="value">{{ progress.total_score || 0 }}</span>
          </div>
          <div class="stat-item">
            <span class="label">状态</span>
            <el-tag :type="getStatusType(progress.status)">
              {{ getStatusText(progress.status) }}
            </el-tag>
          </div>
        </div>
      </div>
    </el-card>
    
    <!-- 步骤列表 -->
    <el-card class="steps-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><List /></el-icon>
          <span>实验步骤</span>
        </div>
      </template>
      
      <el-timeline>
        <el-timeline-item
          v-for="(step, index) in experiment?.steps"
          :key="step.step_id"
          :type="getStepStatus(step)"
          :hollow="!isStepCompleted(step)"
        >
          <el-card class="step-card" shadow="hover">
            <div class="step-header">
              <div class="step-title">
                <span class="step-number">步骤 {{ index + 1 }}</span>
                <h4>{{ step.step_title }}</h4>
              </div>
              <el-tag size="small">{{ step.step_type }}</el-tag>
            </div>
            
            <div class="step-content">
              <p class="requirements">{{ step.requirements }}</p>
              
              <div class="step-meta" v-if="step.expected_result">
                <span class="label">预期结果：</span>
                <span>{{ step.expected_result }}</span>
              </div>
            </div>
            
            <div class="step-footer">
              <el-button
                type="primary"
                @click="startPractice(step)"
              >
                {{ isStepCompleted(step) ? '重新练习' : '开始练习' }}
              </el-button>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
      
      <el-empty v-if="!experiment?.steps?.length" description="暂无步骤" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  InfoFilled,
  TrendCharts,
  List
} from '@element-plus/icons-vue'
import { studentAPI } from '@/api'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const experiment = ref(null)
const progress = ref(null)

const expId = route.params.id

// 加载实验详情
const loadExperiment = async () => {
  loading.value = true
  try {
    const data = await studentAPI.getExperimentDetail(expId)
    experiment.value = data
    progress.value = data.progress
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 获取难度标签类型
const getDifficultyType = (difficulty) => {
  const typeMap = {
    '初级': 'success',
    '中级': 'warning',
    '高级': 'danger'
  }
  return typeMap[difficulty] || 'info'
}

// 获取进度颜色
const getProgressColor = (percentage) => {
  if (percentage < 30) return '#f56c6c'
  if (percentage < 70) return '#e6a23c'
  return '#67c23a'
}

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    'not_started': 'info',
    'in_progress': 'warning',
    'completed': 'success'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const textMap = {
    'not_started': '未开始',
    'in_progress': '进行中',
    'completed': '已完成'
  }
  return textMap[status] || '未知'
}

// 获取步骤状态
const getStepStatus = (step) => {
  // TODO: 根据实际进度判断
  return 'primary'
}

// 判断步骤是否完成
const isStepCompleted = (step) => {
  // TODO: 根据实际进度判断
  return false
}

// 开始练习
const startPractice = (step) => {
  router.push(`/student/practice/${expId}/${step.step_id}`)
}

// 返回
const goBack = () => {
  router.push('/student/experiments')
}

onMounted(() => {
  loadExperiment()
})
</script>

<style scoped lang="scss">
.experiment-detail {
  max-width: 1200px;
  margin: 0 auto;
  
  .page-header {
    margin-bottom: 20px;
    
    .page-title {
      font-size: 20px;
      font-weight: 600;
    }
  }
  
  .info-card,
  .progress-card,
  .steps-card {
    margin-bottom: 20px;
    
    .card-header {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 500;
    }
  }
  
  .progress-card {
    .progress-info {
      .el-progress {
        margin-bottom: 20px;
        
        .progress-text {
          font-size: 14px;
          color: #606266;
        }
      }
      
      .progress-stats {
        display: flex;
        gap: 40px;
        
        .stat-item {
          display: flex;
          align-items: center;
          gap: 10px;
          
          .label {
            color: #909399;
          }
          
          .value {
            font-size: 24px;
            font-weight: 600;
            color: #409eff;
          }
        }
      }
    }
  }
  
  .steps-card {
    .step-card {
      margin-left: 10px;
      
      .step-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 12px;
        
        .step-title {
          .step-number {
            font-size: 12px;
            color: #909399;
            display: block;
            margin-bottom: 4px;
          }
          
          h4 {
            margin: 0;
            font-size: 16px;
            color: #303133;
          }
        }
      }
      
      .step-content {
        .requirements {
          color: #606266;
          line-height: 1.6;
          margin: 0 0 12px 0;
        }
        
        .step-meta {
          font-size: 13px;
          color: #909399;
          
          .label {
            font-weight: 500;
          }
        }
      }
      
      .step-footer {
        margin-top: 16px;
        text-align: right;
      }
    }
  }
}
</style>
