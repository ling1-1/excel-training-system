# Excel实训系统 - 前端项目

## 技术栈

- Vue 3.4
- Vite 5.0
- Element Plus 2.5
- Vue Router 4.2
- Pinia 2.1
- Axios 1.6

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发环境

```bash
npm run dev
```

访问 http://localhost:5173

### 生产构建

```bash
npm run build
```

构建产物在 `dist/` 目录

## 项目结构

```
frontend/
├── public/              # 静态资源
├── src/
│   ├── api/            # API接口定义
│   ├── components/     # 公共组件
│   ├── router/         # 路由配置
│   ├── store/          # Pinia状态管理
│   ├── utils/          # 工具函数
│   ├── views/          # 页面组件
│   │   ├── student/   # 学生端页面
│   │   └── teacher/   # 教师端页面
│   ├── App.vue        # 根组件
│   └── main.js        # 入口文件
├── index.html
├── package.json
└── vite.config.js
```

## 核心功能

### 学生端

- ✅ 查看已发布的实验列表
- ✅ 查看实验详情和要求
- ✅ 上传作业图片（自动上传到TOS）
- ✅ 提交作业并查看AI批改结果
- ✅ 查看学习进度

### 教师端

- ✅ 创建实验（默认草稿状态）
- ✅ 添加实验步骤
- ✅ 上传标准答案图片
- ✅ 发布实验（自动验证）
- ✅ 管理实验（编辑、归档）

## 环境变量

创建 `.env` 文件：

```bash
VITE_API_BASE_URL=http://localhost:5000/api
```

## 关键组件

### ImageUploader

图片上传组件，特性：
- 拖拽上传
- 图片预览
- 自动上传到TOS
- 进度显示
- v-model双向绑定URL

使用示例：

```vue
<ImageUploader
  v-model="imageUrl"
  folder="submissions"
  @upload-success="handleSuccess"
/>
```

### 路由守卫

自动检查登录状态和角色权限：

```javascript
// 需要学生角色
{
  path: '/student',
  meta: { requiresAuth: true, roles: ['student'] }
}

// 需要教师或管理员角色
{
  path: '/teacher',
  meta: { requiresAuth: true, roles: ['teacher', 'admin'] }
}
```

## API调用示例

```javascript
import { studentAPI } from '@/api'

// 获取实验列表
const experiments = await studentAPI.getExperiments({
  page: 1,
  page_size: 20
})

// 提交作业
const result = await studentAPI.submitWork({
  experiment_id: 1,
  step_id: 5,
  image_url: 'https://tos.../image.png'
})
```

## 开发规范

1. **组件命名**：使用PascalCase
2. **文件命名**：使用kebab-case
3. **样式**：使用scoped样式
4. **状态管理**：使用Pinia stores
5. **API调用**：统一使用封装的API方法

## 注意事项

⚠️ **图片上传流程**

1. 用户选择图片
2. 调用 `POST /api/v1/files/upload`
3. 获取返回的TOS URL
4. 使用URL提交表单（不传base64）

⚠️ **认证token**

- token存储在localStorage
- axios自动添加到请求头
- 401错误自动跳转登录

## 部署

### 使用Nginx

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    root /var/www/excel-training/dist;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 使用Docker

```dockerfile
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

## 许可证

MIT
