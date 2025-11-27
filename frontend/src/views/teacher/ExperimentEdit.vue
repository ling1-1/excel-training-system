<template>
  <div class="experiment-edit" v-loading="loading">
    <el-page-header @back="goBack" class="page-header">
      <template #content>
        <span class="page-title">
          {{ isEditing ? '编辑实验' : '创建实验' }}
        </span>
      </template>
    </el-page-header>

    <!-- 基本信息 -->
    <el-card class="info-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><Document /></el-icon>
          <span>基本信息</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="experimentForm"
        :rules="rules"
        label-width="120px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="实验名称" prop="experiment_name">
              <el-input v-model="experimentForm.experiment_name" placeholder="请输入实验名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="难度级别" prop="difficulty">
              <el-select v-model="experimentForm.difficulty" style="width: 100%">
                <el-option label="初级" value="初级" />
                <el-option label="中级" value="中级" />
                <el-option label="高级" value="高级" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="预计时间">
              <el-input-number
                v-model="experimentForm.estimated_time"
                :min="10"
                :max="300"
                :step="10"
                style="width: 200px"
              />
              <span style="margin-left: 10px">分钟</span>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="当前状态">
              <el-tag :type="getStatusType(experimentForm.status)">
                {{ getStatusText(experimentForm.status) }}
              </el-tag>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="实验描述">
          <el-input
            v-model="experimentForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入实验描述"
          />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 步骤管理 -->
    <el-card class="steps-card" shadow="never" v-if="isEditing">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <el-icon><List /></el-icon>
            <span>实验步骤</span>
          </div>
          <el-button type="primary" size="small" @click="addStep">
            <el-icon><Plus /></el-icon>
            添加步骤
          </el-button>
        </div>
      </template>

      <el-table :data="steps" stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="step_title" label="步骤标题" min-width="150" />
        <el-table-column prop="step_type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.step_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="requirements" label="要求" min-width="200" show-overflow-tooltip />
        <el-table-column label="标准答案" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.standard_image_url" type="success" size="small">已上传</el-tag>
            <el-tag v-else type="danger" size="small">未上传</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editStep(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="deleteStep(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!steps.length" description="暂无步骤，请添加步骤">
        <el-button type="primary" @click="addStep">添加步骤</el-button>
      </el-empty>
    </el-card>

    <!-- 底部操作 -->
    <div class="footer-actions">
      <el-button @click="goBack">取消</el-button>
      <el-button type="primary" @click="saveExperiment" :loading="saving">
        保存
      </el-button>
      <el-button
        v-if="isEditing && experimentForm.status === 'draft'"
        type="success"
        @click="publishExperiment"
        :loading="publishing"
      >
        发布
      </el-button>
    </div>

    <!-- 步骤编辑对话框 -->
    <el-dialog
      v-model="stepDialogVisible"
      :title="editingStep ? '编辑步骤' : '添加步骤'"
      width="700px"
    >
      <el-form
        ref="stepFormRef"
        :model="stepForm"
        :rules="stepRules"
        label-width="120px"
      >
        <el-form-item label="步骤标题" prop="step_title">
          <el-input v-model="stepForm.step_title" placeholder="请输入步骤标题" />
        </el-form-item>

        <el-form-item label="步骤类型" prop="step_type">
          <el-select v-model="stepForm.step_type" style="width: 100%">
            <el-option label="数据输入" value="数据输入" />
            <el-option label="公式计算" value="公式计算" />
            <el-option label="格式设置" value="格式设置" />
            <el-option label="图表制作" value="图表制作" />
            <el-option label="数据分析" value="数据分析" />
          </el-select>
        </el-form-item>

        <el-form-item label="操作要求" prop="requirements">
          <el-input
            v-model="stepForm.requirements"
            type="textarea"
            :rows="3"
            placeholder="请详细描述操作要求"
          />
        </el-form-item>

        <el-form-item label="预期结果">
          <el-input
            v-model="stepForm.expected_result"
            type="textarea"
            :rows="2"
            placeholder="请描述预期结果（可选）"
          />
        </el-form-item>

        <el-form-item label="标准答案图片">
          <ImageUploader
            v-model="stepForm.standard_image_url"
            folder="standards"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="stepDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveStep" :loading="savingStep">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, List, Plus } from '@element-plus/icons-vue'
import { teacherAPI } from '@/api'
import ImageUploader from '@/components/ImageUploader.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const saving = ref(false)
const publishing = ref(false)

const expId = route.params.id
const isEditing = computed(() => !!expId)

const formRef = ref(null)
const experimentForm = reactive({
  experiment_name: '',
  difficulty: '初级',
  estimated_time: 30,
  description: '',
  status: 'draft'
})

const rules = {
  experiment_name: [
    { required: true, message: '请输入实验名称', trigger: 'blur' }
  ],
  difficulty: [
    { required: true, message: '请选择难度级别', trigger: 'change' }
  ]
}

const steps = ref([])

// 步骤对话框
const stepDialogVisible = ref(false)
const editingStep = ref(null)
const savingStep = ref(false)
const stepFormRef = ref(null)

const stepForm = reactive({
  step_title: '',
  step_type: '数据输入',
  requirements: '',
  expected_result: '',
  standard_image_url: ''
})

const stepRules = {
  step_title: [
    { required: true, message: '请输入步骤标题', trigger: 'blur' }
  ],
  step_type: [
    { required: true, message: '请选择步骤类型', trigger: 'change' }
  ],
  requirements: [
    { required: true, message: '请输入操作要求', trigger: 'blur' }
  ]
}

// 加载实验详情
const loadExperiment = async () => {
  if (!expId) return

  loading.value = true
  try {
    // TODO: 获取实验详情API
    // const data = await teacherAPI.getExperiment(expId)
    // Object.assign(experimentForm, data)
    // steps.value = data.steps || []
  } catch (error) {
    ElMessage.error('加载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    'draft': 'info',
    'active': 'success',
    'archived': 'warning'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const textMap = {
    'draft': '草稿',
    'active': '已发布',
    'archived': '已归档'
  }
  return textMap[status] || '草稿'
}

// 保存实验
const saveExperiment = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    saving.value = true
    try {
      if (isEditing.value) {
        // TODO: 更新实验
        ElMessage.success('保存成功')
      } else {
        await teacherAPI.createExperiment(experimentForm)
        ElMessage.success('创建成功')
        router.push('/teacher/experiments')
      }
    } catch (error) {
      ElMessage.error('保存失败: ' + error.message)
    } finally {
      saving.value = false
    }
  })
}

// 发布实验
const publishExperiment = async () => {
  try {
    await ElMessageBox.confirm(
      '发布前请确保已添加所有步骤并上传标准答案图片',
      '发布确认',
      { type: 'warning' }
    )

    publishing.value = true
    await teacherAPI.publishExperiment(expId)
    ElMessage.success('发布成功')
    experimentForm.status = 'active'
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('发布失败: ' + (error.message || error))
    }
  } finally {
    publishing.value = false
  }
}

// 添加步骤
const addStep = () => {
  editingStep.value = null
  stepForm.step_title = ''
  stepForm.step_type = '数据输入'
  stepForm.requirements = ''
  stepForm.expected_result = ''
  stepForm.standard_image_url = ''
  stepDialogVisible.value = true
}

// 编辑步骤
const editStep = (row) => {
  editingStep.value = row
  Object.assign(stepForm, row)
  stepDialogVisible.value = true
}

// 保存步骤
const saveStep = async () => {
  if (!stepFormRef.value) return

  await stepFormRef.value.validate(async (valid) => {
    if (!valid) return

    savingStep.value = true
    try {
      if (editingStep.value) {
        await teacherAPI.updateStep(editingStep.value.step_id, stepForm)
        ElMessage.success('更新成功')
      } else {
        await teacherAPI.addStep(expId, stepForm)
        ElMessage.success('添加成功')
      }
      stepDialogVisible.value = false
      loadExperiment()
    } catch (error) {
      ElMessage.error('保存失败: ' + error.message)
    } finally {
      savingStep.value = false
    }
  })
}

// 删除步骤
const deleteStep = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除此步骤吗？', '删除确认', {
      type: 'error'
    })

    await teacherAPI.deleteStep(row.step_id)
    ElMessage.success('删除成功')
    loadExperiment()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + (error.message || error))
    }
  }
}

// 返回
const goBack = () => {
  router.push('/teacher/experiments')
}

onMounted(() => {
  loadExperiment()
})
</script>

<style scoped lang="scss">
.experiment-edit {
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
  .steps-card {
    margin-bottom: 20px;

    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;

      .header-left {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
      }
    }
  }

  .footer-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 20px 0;
  }
}
</style>
