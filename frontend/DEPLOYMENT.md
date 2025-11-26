# 前端部署指南

## 📦 快速部署

### 方式一：开发环境

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 访问 http://localhost:5173
```

### 方式二：生产构建

```bash
cd frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
```

### 方式三：Docker部署

```bash
# 构建镜像
docker build -t excel-training-frontend .

# 运行容器
docker run -d -p 80:80 excel-training-frontend
```

---

## 🔧 环境配置

### 1. 创建环境变量文件

```bash
cd frontend
cp .env.example .env
vim .env
```

### 2. 配置API地址

```bash
# .env
VITE_API_BASE_URL=http://localhost:5000/api
```

**生产环境：**
```bash
VITE_API_BASE_URL=https://api.your-domain.com/api
```

---

## 🚀 核心功能说明

### 图片上传流程 ⭐

前端使用 `ImageUploader` 组件，完整流程：

```javascript
// 1. 用户选择图片
const file = event.target.files[0]

// 2. 调用上传API
const result = await fileAPI.upload(file, 'submissions')

// 3. 获取TOS URL
const imageUrl = result.url  // https://tos.../image.png

// 4. 使用URL提交表单
await studentAPI.submitWork({
  experiment_id: 1,
  step_id: 5,
  image_url: imageUrl  // ⭐ 使用URL，不用base64
})
```

### 认证流程

```javascript
// 1. 登录
const { token, user } = await authAPI.login({
  username: 'student',
  password: 'student123'
})

// 2. 保存token到localStorage
localStorage.setItem('token', token)

// 3. 后续请求自动添加token
// axios拦截器会自动添加：
// Authorization: Bearer <token>
```

---

## 📱 页面说明

### 学生端页面

#### 1. 实验列表 (`/student/experiments`)

**功能：**
- 查看所有已发布的实验（只显示status='active'的）
- 按难度筛选
- 显示进度
- 搜索实验

**关键代码：**
```javascript
// 只获取已发布的实验
const data = await studentAPI.getExperiments({
  page: 1,
  page_size: 20
})
// 后端只返回status='active'的实验
```

#### 2. 练习页面 (`/student/practice/:expId/:stepId`)

**功能：**
- 查看操作要求
- 查看标准答案图片
- 上传作业图片
- 提交并查看AI批改结果

**关键组件：**
```vue
<ImageUploader
  v-model="submittedImageUrl"
  folder="submissions"
  @upload-success="handleUploadSuccess"
/>
```

### 教师端页面

#### 1. 实验管理 (`/teacher/experiments`)

**功能：**
- 创建实验（默认draft状态）
- 查看实验列表（按状态筛选）
- 发布/归档实验
- 编辑实验

**状态说明：**
- `draft` - 草稿（创建时的默认状态）
- `active` - 已发布（学生可见）
- `archived` - 已归档

#### 2. 实验编辑 (`/teacher/experiment/:id/edit`)

**功能：**
- 编辑实验基本信息
- 添加/编辑步骤
- 上传标准答案图片
- 配置AI提示词模板

---

## 🔌 API集成

### 统一请求封装

所有API请求通过 `src/utils/request.js` 统一处理：

```javascript
import request from '@/utils/request'

// 自动添加token
// 自动处理错误
// 自动提示消息

const response = await request({
  url: '/v1/student/experiments',
  method: 'get'
})
```

### API分类

```javascript
import { authAPI, studentAPI, teacherAPI, fileAPI } from '@/api'

// 认证
await authAPI.login(credentials)

// 学生端
await studentAPI.getExperiments()
await studentAPI.submitWork(data)

// 教师端
await teacherAPI.createExperiment(data)
await teacherAPI.publishExperiment(id)

// 文件上传
await fileAPI.upload(file, folder)
```

---

## 🎨 UI组件

### Element Plus

项目使用Element Plus作为UI库：

```javascript
import { ElMessage, ElMessageBox } from 'element-plus'

// 消息提示
ElMessage.success('操作成功')
ElMessage.error('操作失败')

// 确认对话框
await ElMessageBox.confirm('确定要删除吗？')
```

### 自定义组件

#### ImageUploader

图片上传组件，支持：
- ✅ 拖拽上传
- ✅ 图片预览
- ✅ 自动上传到TOS
- ✅ 进度显示
- ✅ v-model绑定

使用示例：
```vue
<ImageUploader
  v-model="imageUrl"
  folder="uploads"
  @upload-success="handleSuccess"
/>
```

---

## 🔒 路由守卫

自动检查认证和权限：

```javascript
// router/index.js

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 需要登录
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next('/login')
    return
  }
  
  // 需要特定角色
  if (to.meta.roles && !to.meta.roles.includes(userStore.user.role)) {
    next('/')
    return
  }
  
  next()
})
```

---

## 📊 状态管理

使用Pinia管理全局状态：

### User Store

```javascript
import { useUserStore } from '@/store/user'

const userStore = useUserStore()

// 状态
userStore.token
userStore.user

// Getters
userStore.isLoggedIn
userStore.isStudent
userStore.isTeacher

// Actions
await userStore.login(credentials)
userStore.logout()
await userStore.refreshUserInfo()
```

---

## 🐛 常见问题

### Q1: 跨域问题

开发环境已配置代理：

```javascript
// vite.config.js
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
```

### Q2: 图片上传失败

检查：
1. 后端TOS配置是否正确
2. 文件大小是否超过限制（5MB）
3. 文件类型是否支持（PNG、JPG）

### Q3: 401未授权

原因：
- token过期
- token无效

解决：
- 会自动跳转到登录页
- 重新登录即可

### Q4: 图片URL过期

TOS URL默认7天有效期，过期后需要重新获取。

---

## 📦 生产部署

### Nginx配置

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # 前端静态文件
    root /var/www/excel-training/dist;
    index index.html;
    
    # SPA路由配置
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API代理
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

### Docker部署

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

```bash
# 构建和运行
docker build -t excel-training-frontend .
docker run -d -p 80:80 excel-training-frontend
```

---

## ✅ 部署检查清单

- [ ] npm install 成功
- [ ] npm run build 成功
- [ ] 环境变量配置正确
- [ ] API地址配置正确
- [ ] 静态文件部署成功
- [ ] Nginx配置正确
- [ ] 可以访问首页
- [ ] 可以正常登录
- [ ] 图片上传功能正常
- [ ] AI批改功能正常

---

## 🎯 性能优化

### 1. 代码分割

Vite自动进行代码分割，按路由懒加载：

```javascript
{
  path: '/student/experiments',
  component: () => import('@/views/student/Experiments.vue')
}
```

### 2. 图片优化

- 使用WebP格式
- 懒加载图片
- 图片压缩

### 3. 缓存策略

```nginx
# 静态资源长期缓存
location ~* \.(js|css|png|jpg)$ {
    expires 30d;
}

# HTML不缓存
location ~* \.html$ {
    expires -1;
}
```

---

**部署完成后，访问系统首页进行测试！** 🎉
