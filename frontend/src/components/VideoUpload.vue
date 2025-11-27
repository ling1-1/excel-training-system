<template>
  <div class="video-upload">
    <el-upload
      class="upload-demo"
      :action="uploadUrl"
      :headers="uploadHeaders"
      :show-file-list="false"
      :before-upload="beforeUpload"
      :on-success="handleSuccess"
      :on-error="handleError"
    >
      <el-button type="primary" :loading="uploading">
        <el-icon><Upload /></el-icon>
        上传视频
      </el-button>
    </el-upload>
    
    <div v-if="videoUrl" class="video-preview">
      <video :src="videoUrl" controls style="max-width: 100%; max-height: 300px;" />
      <el-button type="danger" size="small" @click="removeVideo">删除</el-button>
    </div>
    
    <div class="upload-tip">
      <el-text type="info" size="small">
        支持mp4、avi、mov格式，大小不超过50MB
      </el-text>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue'])

const uploadUrl = ref(import.meta.env.VITE_API_BASE_URL + '/api/v1/files/upload?file_type=video')
const uploadHeaders = ref({
  'Authorization': `Bearer ${localStorage.getItem('token')}`
})

const uploading = ref(false)
const videoUrl = ref(props.modelValue)

watch(() => props.modelValue, (val) => {
  videoUrl.value = val
})

const beforeUpload = (file) => {
  const isVideo = ['video/mp4', 'video/avi', 'video/quicktime'].includes(file.type)
  const isLt50M = file.size / 1024 / 1024 < 50
  
  if (!isVideo) {
    ElMessage.error('只能上传mp4、avi、mov格式的视频！')
    return false
  }
  if (!isLt50M) {
    ElMessage.error('视频大小不能超过50MB！')
    return false
  }
  
  uploading.value = true
  return true
}

const handleSuccess = (response) => {
  uploading.value = false
  if (response.code === 200) {
    videoUrl.value = response.data.url
    emit('update:modelValue', response.data.url)
    ElMessage.success('视频上传成功')
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

const handleError = (error) => {
  uploading.value = false
  console.error('上传失败:', error)
  ElMessage.error('视频上传失败')
}

const removeVideo = () => {
  videoUrl.value = ''
  emit('update:modelValue', '')
}
</script>

<style scoped>
.video-upload {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.video-preview {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: flex-start;
}

.upload-tip {
  margin-top: 5px;
}
</style>
