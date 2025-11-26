<template>
  <div class="practice-page" v-loading="loading">
    <el-page-header @back="goBack" class="page-header">
      <template #content>
        <span class="page-title">{{ stepInfo?.step_title }}</span>
      </template>
    </el-page-header>
    
    <el-row :gutter="20" class="content">
      <!-- 左侧：要求和标准答案 -->
      <el-col :xs="24" :lg="12">
        <el-card class="step-card" shadow="never">
          <template #header>
            <div class="card-header">
              <el-icon><Document /></el-icon>
              <span>操作要求</span>
            </div>
          </template>
          
          <div class="step-info">
            <div class="info-item">
              <label>步骤类型：</label>
              <el-tag>{{ stepInfo?.step_type }}</el-tag>
            </div>
            
            <div class="info-item">
              <label>操作要求：</label>
              <p>{{ stepInfo?.requirements }}</p>
            </div>
            
            <div class="info-item" v-if="stepInfo?.expected_result">
              <label>预期结果：</label>
              <p>{{ stepInfo.expected_result }}</p>
            </div>
          </div>
          
          <!-- 标准答案图片 -->
          <div class="standard-image" v-if="stepInfo?.standard_image_url">
            <div class="section-title">
              <el-icon><Picture /></el-icon>
              <span>标准答案</span>
            </div>
            <el-image
              :src="stepInfo.standard_image_url"
              fit="contain"
              :preview-src-list="[stepInfo.standard_image_url]"
              preview-teleported
            />
          </div>
        </el-card>
      </el-col>
      
      <!-- 右侧：上传和批改结果 -->
      <el-col :xs="24" :lg="12">
        <el-card class="upload-card" shadow="never">
          <template #header>
            <div class="card-header">
              <el-icon><Upload /></el-icon>
              <span>提交作业</span>
            </div>
          </template>
          
          <!-- 图片上传 -->
          <ImageUploader
            v-model="submittedImageUrl"
            folder="submissions"
            @upload-success="handleUploadSuccess"
          />
          
          <el-button
            type="primary"
            size="large"
            :disabled="!submittedImageUrl || submitting"
            :loading="submitting"
            @click="submitWork"
            style="width: 100%; margin-top: 20px"
          >
            提交批改
          </el-button>
        </el-card>
        
        <!-- 批改结果 -->
        <el-card
          v-if="gradingResult"
          class="result-card"
          shadow="never"
          :class="{ 'result-correct': gradingResult.is_correct }"
        >
          <template #header>
            <div class="card-header">
              <el-icon><Checked /></el-icon>
              <span>批改结果</span>
            </div>
          </template>
          
          <div class="result-content">
            <!-- 结果概览 -->
            <div class="result-summary">
              <el-result
                :icon="gradingResult.is_correct ? 'success' : 'error'"
                :title="gradingResult.is_correct ? '答案正确' : '答案错误'"
              >
                <template #sub-title>
                  <div class="result-meta">
                    <div class="score">得分：{{ gradingResult.score }}</div>
                    <div class="confidence">
                      置信度：{{ (gradingResult.confidence * 100).toFixed(1) }}%
                    </div>
                  </div>
                </template>
              </el-result>
            </div>
            
            <!-- 验证点 -->
            <div class="verification-points" v-if="gradingResult.verification_points?.length">
              <div class="section-title">验证点</div>
              <ul>
                <li
                  v-for="(point, index) in gradingResult.verification_points"
                  :key="index"
                >
                  {{ point }}
                </li>
              </ul>
            </div>
            
            <!-- 错误详情 -->
            <div class="error-details" v-if="!gradingResult.is_correct && gradingResult.error_details">
              <div class="section-title">错误详情</div>
              <el-alert
                :title="gradingResult.error_type"
                type="error"
                :closable="false"
              >
                <p>{{ gradingResult.error_details }}</p>
              </el-alert>
            </div>
            
            <!-- 改进建议 -->
            <div class="suggestions" v-if="gradingResult.suggestions?.length">
              <div class="section-title">改进建议</div>
              <ul>
                <li
                  v-for="(suggestion, index) in gradingResult.suggestions"
                  :key="index"
                >
                  {{ suggestion }}
                </li>
              </ul>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Document,
  Picture,
  Upload,
  Checked
} from '@element-plus/icons-vue'
import { studentAPI } from '@/api'
import ImageUploader from '@/components/ImageUploader.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const submitting = ref(false)
const stepInfo = ref(null)
const submittedImageUrl = ref('')
const gradingResult = ref(null)

const expId = route.params.expId
const stepId = route.params.stepId

// 加载步骤信息
const loadStepInfo = async () => {
  loading.value = true
  try {
    const data = await studentAPI.getExperimentDetail(expId)
    stepInfo.value = data.steps.find(s => s.step_id == stepId)
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 图片上传成功
const handleUploadSuccess = (result) => {
  console.log('上传成功:', result)
}

// 提交作业
const submitWork = async () => {
  if (!submittedImageUrl.value) {
    ElMessage.warning('请先上传作业图片')
    return
  }
  
  submitting.value = true
  gradingResult.value = null
  
  try {
    const result = await studentAPI.submitWork({
      experiment_id: parseInt(expId),
      step_id: parseInt(stepId),
      image_url: submittedImageUrl.value
    })
    
    gradingResult.value = result.grading_result
    
    if (result.grading_result.is_correct) {
      ElMessage.success('答案正确！')
    } else {
      ElMessage.warning('答案有误，请查看批改结果')
    }
  } catch (error) {
    ElMessage.error('提交失败: ' + error.message)
  } finally {
    submitting.value = false
  }
}

// 返回
const goBack = () => {
  router.back()
}

onMounted(() => {
  loadStepInfo()
})
</script>

<style scoped lang="scss">
.practice-page {
  padding: 20px;
  
  .page-header {
    margin-bottom: 20px;
    
    .page-title {
      font-size: 20px;
      font-weight: 500;
    }
  }
  
  .content {
    .step-card,
    .upload-card,
    .result-card {
      margin-bottom: 20px;
      
      .card-header {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
      }
    }
    
    .step-info {
      .info-item {
        margin-bottom: 16px;
        
        label {
          font-weight: 500;
          color: #606266;
          margin-bottom: 8px;
          display: block;
        }
        
        p {
          margin: 0;
          color: #303133;
          line-height: 1.6;
        }
      }
    }
    
    .standard-image {
      margin-top: 20px;
      
      .section-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        margin-bottom: 12px;
      }
      
      .el-image {
        width: 100%;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
      }
    }
    
    .result-card {
      &.result-correct {
        border-color: #67c23a;
      }
      
      .result-content {
        .result-summary {
          text-align: center;
          
          .result-meta {
            display: flex;
            justify-content: center;
            gap: 20px;
            font-size: 16px;
            
            .score {
              color: #409eff;
            }
            
            .confidence {
              color: #67c23a;
            }
          }
        }
        
        .section-title {
          font-weight: 500;
          color: #303133;
          margin: 20px 0 12px;
          padding-left: 12px;
          border-left: 3px solid #409eff;
        }
        
        .verification-points,
        .suggestions {
          ul {
            margin: 0;
            padding-left: 24px;
            
            li {
              margin-bottom: 8px;
              line-height: 1.6;
              color: #606266;
            }
          }
        }
        
        .error-details {
          .el-alert {
            p {
              margin: 8px 0 0;
              line-height: 1.6;
            }
          }
        }
      }
    }
  }
}
</style>
