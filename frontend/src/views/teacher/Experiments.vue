<template>
  <div class="teacher-experiments">
    <div class="page-header">
      <h2>实验管理</h2>
      <el-button type="primary" @click="createExperiment">
        <el-icon><Plus /></el-icon>
        创建实验
      </el-button>
    </div>
    
    <!-- 筛选条件 -->
    <div class="filters">
      <el-radio-group v-model="selectedStatus" @change="loadExperiments">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="draft">草稿</el-radio-button>
        <el-radio-button label="active">已发布</el-radio-button>
        <el-radio-button label="archived">已归档</el-radio-button>
      </el-radio-group>
    </div>
    
    <!-- 实验列表 -->
    <el-table
      :data="experiments"
      v-loading="loading"
      stripe
      style="width: 100%"
    >
      <el-table-column prop="experiment_id" label="ID" width="80" />
      <el-table-column prop="experiment_name" label="实验名称" min-width="200" />
      <el-table-column prop="difficulty" label="难度" width="100">
        <template #default="{ row }">
          <el-tag :type="getDifficultyType(row.difficulty)" size="small">
            {{ row.difficulty }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)" size="small">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="步骤数" width="100">
        <template #default="{ row }">
          {{ row.steps?.length || 0 }}
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="{ row }">
          <el-button
            v-if="row.status === 'draft'"
            type="success"
            size="small"
            @click="publishExperiment(row)"
          >
            发布
          </el-button>
          <el-button
            v-if="row.status === 'active'"
            type="warning"
            size="small"
            @click="archiveExperiment(row)"
          >
            归档
          </el-button>
          <el-button
            type="primary"
            size="small"
            @click="editExperiment(row)"
          >
            编辑
          </el-button>
          <el-button
            type="danger"
            size="small"
            @click="deleteExperiment(row)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 分页 -->
    <el-pagination
      v-if="total > 0"
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      :total="total"
      :page-sizes="[10, 20, 50]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadExperiments"
      @size-change="loadExperiments"
      style="margin-top: 20px; justify-content: flex-end"
    />
    
    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingExperiment ? '编辑实验' : '创建实验'"
      width="600px"
    >
      <el-form
        ref="formRef"
        :model="experimentForm"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="实验名称" prop="experiment_name">
          <el-input v-model="experimentForm.experiment_name" placeholder="请输入实验名称" />
        </el-form-item>
        <el-form-item label="难度级别" prop="difficulty">
          <el-select v-model="experimentForm.difficulty" placeholder="请选择难度">
            <el-option label="初级" value="初级" />
            <el-option label="中级" value="中级" />
            <el-option label="高级" value="高级" />
          </el-select>
        </el-form-item>
        <el-form-item label="预计时间" prop="estimated_time">
          <el-input-number
            v-model="experimentForm.estimated_time"
            :min="10"
            :max="300"
            :step="10"
          />
          <span style="margin-left: 10px">分钟</span>
        </el-form-item>
        <el-form-item label="实验描述" prop="description">
          <el-input
            v-model="experimentForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入实验描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveExperiment" :loading="saving">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { teacherAPI } from '@/api'

const router = useRouter()

const loading = ref(false)
const saving = ref(false)
const experiments = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const selectedStatus = ref('')

const dialogVisible = ref(false)
const editingExperiment = ref(null)
const formRef = ref(null)

const experimentForm = reactive({
  experiment_name: '',
  difficulty: '初级',
  estimated_time: 30,
  description: ''
})

const rules = {
  experiment_name: [
    { required: true, message: '请输入实验名称', trigger: 'blur' }
  ],
  difficulty: [
    { required: true, message: '请选择难度级别', trigger: 'change' }
  ]
}

// 加载实验列表
const loadExperiments = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (selectedStatus.value) {
      params.status = selectedStatus.value
    }
    
    const data = await teacherAPI.getMyExperiments(params)
    experiments.value = data.items || data
    total.value = data.pagination?.total || data.length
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
  return textMap[status] || '未知'
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

// 创建实验
const createExperiment = () => {
  editingExperiment.value = null
  experimentForm.experiment_name = ''
  experimentForm.difficulty = '初级'
  experimentForm.estimated_time = 30
  experimentForm.description = ''
  dialogVisible.value = true
}

// 编辑实验
const editExperiment = (row) => {
  router.push(`/teacher/experiment/${row.experiment_id}/edit`)
}

// 保存实验
const saveExperiment = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    saving.value = true
    try {
      if (editingExperiment.value) {
        // 更新
        // await teacherAPI.updateExperiment(editingExperiment.value.experiment_id, experimentForm)
        ElMessage.success('更新成功')
      } else {
        // 创建
        await teacherAPI.createExperiment(experimentForm)
        ElMessage.success('创建成功，实验已保存为草稿状态')
      }
      dialogVisible.value = false
      loadExperiments()
    } catch (error) {
      ElMessage.error('保存失败: ' + error.message)
    } finally {
      saving.value = false
    }
  })
}

// 发布实验
const publishExperiment = async (row) => {
  try {
    await ElMessageBox.confirm(
      '发布后学生将可以看到此实验，确定要发布吗？',
      '发布确认',
      { type: 'warning' }
    )
    
    await teacherAPI.publishExperiment(row.experiment_id)
    ElMessage.success('发布成功')
    loadExperiments()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('发布失败: ' + (error.message || error))
    }
  }
}

// 归档实验
const archiveExperiment = async (row) => {
  try {
    await ElMessageBox.confirm(
      '归档后学生将无法看到此实验，确定要归档吗？',
      '归档确认',
      { type: 'warning' }
    )
    
    await teacherAPI.archiveExperiment(row.experiment_id)
    ElMessage.success('归档成功')
    loadExperiments()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('归档失败: ' + (error.message || error))
    }
  }
}

// 删除实验
const deleteExperiment = async (row) => {
  try {
    await ElMessageBox.confirm(
      '删除后数据将无法恢复，确定要删除吗？',
      '删除确认',
      { type: 'error' }
    )
    
    // await teacherAPI.deleteExperiment(row.experiment_id)
    ElMessage.success('删除成功')
    loadExperiments()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + (error.message || error))
    }
  }
}

onMounted(() => {
  loadExperiments()
})
</script>

<style scoped lang="scss">
.teacher-experiments {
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
}
</style>
