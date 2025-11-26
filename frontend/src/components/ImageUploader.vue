<template>
  <div class="image-uploader">
    <el-upload
      :show-file-list="false"
      :before-upload="beforeUpload"
      :http-request="customUpload"
      :disabled="uploading"
      drag
    >
      <div v-if="!imageUrl" class="upload-placeholder">
        <el-icon class="upload-icon"><Plus /></el-icon>
        <div class="upload-text">点击或拖拽上传图片</div>
        <div class="upload-hint">支持PNG、JPG格式，大小不超过5MB</div>
      </div>
      <div v-else class="image-preview">
        <img :src="imageUrl" alt="预览">
        <div class="image-overlay">
          <el-icon class="preview-icon" @click.stop="handlePreview">
            <ZoomIn />
          </el-icon>
          <el-icon class="delete-icon" @click.stop="handleRemove">
            <Delete />
          </el-icon>
        </div>
      </div>
    </el-upload>
    
    <el-progress
      v-if="uploading"
      :percentage="uploadProgress"
      :status="uploadProgress === 100 ? 'success' : ''"
    />
    
    <!-- 图片预览对话框 -->
    <el-dialog v-model="previewVisible" title="图片预览" width="70%">
      <img :src="imageUrl" alt="预览" style="width: 100%">
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, ZoomIn, Delete } from '@element-plus/icons-vue'
import { fileAPI } from '@/api'

const props = defineProps({
  modelValue: String, // v-model绑定的URL
  folder: {
    type: String,
    default: 'uploads'
  }
})

const emit = defineEmits(['update:modelValue', 'upload-success'])

const imageUrl = ref(props.modelValue)
const uploading = ref(false)
const uploadProgress = ref(0)
const previewVisible = ref(false)

// 监听外部值变化
watch(() => props.modelValue, (val) => {
  imageUrl.value = val
})

// 上传前验证
const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过5MB')
    return false
  }
  return true
}

// 自定义上传
const customUpload = async ({ file }) => {
  uploading.value = true
  uploadProgress.value = 0
  
  try {
    // 模拟上传进度
    const progressInterval = setInterval(() => {
      if (uploadProgress.value < 90) {
        uploadProgress.value += 10
      }
    }, 200)
    
    // 调用上传API
    const result = await fileAPI.upload(file, props.folder)
    
    clearInterval(progressInterval)
    uploadProgress.value = 100
    
    // 更新图片URL
    imageUrl.value = result.url
    emit('update:modelValue', result.url)
    emit('upload-success', result)
    
    ElMessage.success('上传成功')
  } catch (error) {
    ElMessage.error('上传失败: ' + error.message)
  } finally {
    uploading.value = false
    setTimeout(() => {
      uploadProgress.value = 0
    }, 1000)
  }
}

// 预览图片
const handlePreview = () => {
  previewVisible.value = true
}

// 删除图片
const handleRemove = () => {
  imageUrl.value = ''
  emit('update:modelValue', '')
}
</script>

<style scoped lang="scss">
.image-uploader {
  width: 100%;
  
  :deep(.el-upload) {
    width: 100%;
    border: 2px dashed #d9d9d9;
    border-radius: 8px;
    cursor: pointer;
    overflow: hidden;
    transition: all 0.3s;
    
    &:hover {
      border-color: #409eff;
    }
  }
  
  .upload-placeholder {
    padding: 40px 0;
    text-align: center;
    
    .upload-icon {
      font-size: 48px;
      color: #8c939d;
      margin-bottom: 16px;
    }
    
    .upload-text {
      font-size: 14px;
      color: #606266;
      margin-bottom: 8px;
    }
    
    .upload-hint {
      font-size: 12px;
      color: #909399;
    }
  }
  
  .image-preview {
    position: relative;
    width: 100%;
    height: 300px;
    
    img {
      width: 100%;
      height: 100%;
      object-fit: contain;
    }
    
    .image-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 20px;
      opacity: 0;
      transition: opacity 0.3s;
      
      .el-icon {
        font-size: 24px;
        color: white;
        cursor: pointer;
        
        &:hover {
          transform: scale(1.2);
        }
      }
    }
    
    &:hover .image-overlay {
      opacity: 1;
    }
  }
  
  .el-progress {
    margin-top: 10px;
  }
}
</style>
