<template>
  <div class="experiments-page">
    <div class="page-header">
      <h2>实验列表</h2>
      <el-input
        v-model="searchQuery"
        placeholder="搜索实验"
        style="width: 300px"
        clearable
        @input="handleSearch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
    </div>
    
    <!-- 筛选条件 -->
    <div class="filters">
      <el-radio-group v-model="selectedDifficulty" @change="loadExperiments">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="初级">初级</el-radio-button>
        <el-radio-button label="中级">中级</el-radio-button>
        <el-radio-button label="高级">高级</el-radio-button>
      </el-radio-group>
    </div>
    
    <!-- 实验列表 -->
    <el-row :gutter="20" v-loading="loading">
      <el-col
        v-for="exp in experiments"
        :key="exp.experiment_id"
        :xs="24"
        :sm="12"
        :md="8"
        :lg="6"
      >
        <el-card class="experiment-card" shadow="hover">
          <div class="card-header">
            <h3>{{ exp.experiment_name }}</h3>
            <el-tag :type="getDifficultyType(exp.difficulty)">
              {{ exp.difficulty }}
            </el-tag>
          </div>
          
          <div class="card-content">
            <p class="description">{{ exp.description || '暂无描述' }}</p>
            
            <div class="meta">
              <div class="meta-item">
                <el-icon><Clock /></el-icon>
                <span>{{ exp.estimated_time || 30 }}分钟</span>
              </div>
              <div class="meta-item">
                <el-icon><Document /></el-icon>
                <span>{{ getStepCount(exp) }}个步骤</span>
              </div>
            </div>
            
            <!-- 进度 -->
            <div v-if="exp.progress" class="progress">
              <el-progress
                :percentage="exp.progress.completion_rate"
                :color="getProgressColor(exp.progress.completion_rate)"
              />
              <span class="progress-text">
                已完成 {{ exp.progress.completed_steps }}/{{ exp.progress.total_steps }}
              </span>
            </div>
          </div>
          
          <div class="card-footer">
            <el-button
              type="primary"
              @click="goToExperiment(exp.experiment_id)"
            >
              {{ exp.progress?.status === 'completed' ? '查看详情' : '开始练习' }}
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 分页 -->
    <el-pagination
      v-if="total > 0"
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      :total="total"
      :page-sizes="[12, 24, 48]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadExperiments"
      @size-change="loadExperiments"
    />
    
    <!-- 空状态 -->
    <el-empty
      v-if="!loading && experiments.length === 0"
      description="暂无实验"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, Clock, Document } from '@element-plus/icons-vue'
import { studentAPI } from '@/api'

const router = useRouter()

const loading = ref(false)
const experiments = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)
const searchQuery = ref('')
const selectedDifficulty = ref('')

// 加载实验列表
const loadExperiments = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    if (selectedDifficulty.value) {
      params.difficulty = selectedDifficulty.value
    }
    
    const data = await studentAPI.getExperiments(params)
    experiments.value = data.items
    total.value = data.pagination.total
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  // TODO: 实现搜索功能
  loadExperiments()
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

// 获取步骤数量
const getStepCount = (exp) => {
  return exp.steps?.length || 0
}

// 获取进度颜色
const getProgressColor = (percentage) => {
  if (percentage < 30) return '#f56c6c'
  if (percentage < 70) return '#e6a23c'
  return '#67c23a'
}

// 跳转到实验详情
const goToExperiment = (id) => {
  router.push(`/student/experiment/${id}`)
}

onMounted(() => {
  loadExperiments()
})
</script>

<style scoped lang="scss">
.experiments-page {
  padding: 20px;
  
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    
    h2 {
      margin: 0;
      font-size: 24px;
      color: #303133;
    }
  }
  
  .filters {
    margin-bottom: 20px;
  }
  
  .experiment-card {
    margin-bottom: 20px;
    transition: transform 0.3s;
    
    &:hover {
      transform: translateY(-4px);
    }
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 12px;
      
      h3 {
        margin: 0;
        font-size: 18px;
        color: #303133;
        flex: 1;
        margin-right: 10px;
      }
    }
    
    .card-content {
      .description {
        color: #606266;
        font-size: 14px;
        margin-bottom: 12px;
        line-height: 1.5;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }
      
      .meta {
        display: flex;
        gap: 16px;
        margin-bottom: 12px;
        
        .meta-item {
          display: flex;
          align-items: center;
          gap: 4px;
          color: #909399;
          font-size: 13px;
        }
      }
      
      .progress {
        .progress-text {
          display: block;
          margin-top: 4px;
          font-size: 12px;
          color: #909399;
        }
      }
    }
    
    .card-footer {
      margin-top: 16px;
      text-align: right;
    }
  }
  
  .el-pagination {
    margin-top: 20px;
    justify-content: center;
  }
}
</style>
