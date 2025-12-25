<template>
  <Layout :userInfo="userStore.userInfo">
    <div class="dashboard-content">
      <!-- 顶部导航栏 -->
      <header class="main-header">
        <div class="header-left">
          <h1 class="page-title">{{ pageTitle }}</h1>
        </div>
        
        <div class="header-right">
          <div class="header-actions">


          </div>
        </div>
      </header>
      
      <!-- 内容区域 -->
      <div class="content-wrapper">
        <!-- 欢迎区域 -->
        <section class="welcome-section">
          <div class="welcome-card">
            <div class="welcome-content">
              <h2>欢迎回来，{{ username }}！</h2>
              <p>今天是个创作的好日子，有什么可以帮助您实现的？</p>
            </div>
            <div class="welcome-illustration">
              <div class="illustration-icon">🚀</div>
            </div>
          </div>
        </section>
        
        <!-- 工作流列表 -->
        <section class="dashboard-section">
          <div class="dashboard-grid">
            <!-- 工作流列表 -->
            <el-card class="dashboard-card" shadow="hover">
              <template #header>
                <div class="card-header">
                  <h3>工作流列表</h3>
                  <el-button type="text" size="small" @click="$router.push('/workflows')">查看全部</el-button>
                </div>
              </template>
              <div class="workflow-list" v-loading="loading">
                <div class="workflow-item" v-for="workflow in workflows.slice(0, 10)" :key="workflow.id">
                  <div class="workflow-icon">📋</div>
                  <div class="workflow-content">
                    <div class="workflow-title">{{ workflow.name }}</div>
                    <div class="workflow-description">{{ workflow.description || '暂无描述' }}</div>
                    <div class="workflow-meta">
                      <span class="workflow-status" :class="workflow.status === 1 ? 'active' : 'inactive'">
                        {{ workflow.status === 1 ? '活跃' : '停用' }}
                      </span>
                      <span class="workflow-time">{{ formatTime(workflow.updatedAt) }}</span>
                    </div>
                  </div>
                  <el-button type="text" size="small" class="workflow-action" @click="$router.push(`/workflows/${workflow.id}`)">
                    查看
                  </el-button>
                </div>
                <div v-if="workflows.length === 0 && !loading" class="empty-state">
                  <div class="empty-icon">📋</div>
                  <p>暂无工作流</p>
                </div>
              </div>
            </el-card>
          </div>
        </section>
      </div>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import Layout from '../components/Layout.vue'
import { useUserStore } from '../stores/userStore'
import { getWorkflows } from '../api/workflow'

const router = useRouter()
const userStore = useUserStore()

// 用户信息
const username = ref('用户')

// 工作流列表数据
const workflows = ref([])
const loading = ref(false)

// 格式化时间
const formatTime = (timeString) => {
  if (!timeString) return '未知时间'
  
  try {
    const date = new Date(timeString)
    const now = new Date()
    const diffMs = now - date
    const diffMins = Math.floor(diffMs / (1000 * 60))
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
    
    if (diffMins < 60) {
      return `${diffMins}分钟前`
    } else if (diffHours < 24) {
      return `${diffHours}小时前`
    } else if (diffDays < 7) {
      return `${diffDays}天前`
    } else {
      return date.toLocaleDateString('zh-CN')
    }
  } catch (error) {
    return '未知时间'
  }
}

// 获取工作流列表
const fetchWorkflows = async () => {
  loading.value = true
  try {
    const response = await getWorkflows()
    if (response && response.data) {
      // 按更新时间倒序排序，只显示前10条
      workflows.value = response.data
        .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt))
        .slice(0, 10)
    }
  } catch (error) {
    console.error('获取工作流列表失败:', error)
    ElMessage.error('获取工作流列表失败')
  } finally {
    loading.value = false
  }
}

// 页面加载时执行
onMounted(async () => {
  // 从localStorage获取用户信息作为初始值
  const savedUsername = localStorage.getItem('username')
  if (savedUsername) {
    username.value = savedUsername
  }
  
  // 初始化用户信息（从API获取）
  await userStore.initializeUserInfo()
  
  // 优先使用昵称，其次使用用户名
  if (userStore.userInfo && userStore.userInfo.nickname) {
    username.value = userStore.userInfo.nickname
  } else if (userStore.displayName && userStore.displayName !== '用户') {
    username.value = userStore.displayName
  }
  
  // 获取工作流列表
  await fetchWorkflows()
})
</script>

<style scoped>
/* 主容器 */
.dashboard-content {
  padding: 24px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 64px); /* 减去顶部导航栏高度 */
}

/* 标题样式 - 顶部导航栏由Layout组件提供 */

/* 内容区域直接使用dashboard-content作为包装器 */

/* 欢迎区域 */
.welcome-section {
  margin-bottom: 24px;
}

.welcome-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: #ffffff;
}

.welcome-content h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
}

.welcome-content p {
  margin: 0 0 16px 0;
  opacity: 0.9;
  font-size: 14px;
}

.welcome-btn {
  background-color: #ffffff;
  color: #667eea;
  border: none;
  transition: all 0.3s ease;
}

.welcome-btn:hover {
  background-color: rgba(255, 255, 255, 0.9);
  color: #764ba2;
}

.welcome-illustration {
  margin-left: 40px;
}

.illustration-icon {
  font-size: 64px;
  opacity: 0.8;
}

/* 统计卡片 */
.stats-section {
  margin-bottom: 24px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.stat-card {
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 28px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.task-icon {
  background-color: #ecf5ff;
  color: #409eff;
}

.completed-icon {
  background-color: #f0f9ff;
  color: #67c23a;
}

.agent-icon {
  background-color: #fdf6ec;
  color: #e6a23c;
}

.efficiency-icon {
  background-color: #fef0f0;
  color: #f56c6c;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.stat-trend.positive {
  color: #67c23a;
}

.stat-trend.negative {
  color: #f56c6c;
}

/* 仪表盘区域 */
.dashboard-section {
  margin-bottom: 24px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}

.dashboard-card {
  height: 100%;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
}

.range-select {
  width: 120px;
}

/* 工作流列表 */
.workflow-list {
  max-height: 300px;
  overflow-y: auto;
}

.workflow-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.workflow-item:last-child {
  border-bottom: none;
}

.workflow-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  background-color: #f5f7fa;
}

.workflow-content {
  flex: 1;
}

.workflow-title {
  font-size: 14px;
  color: #2c3e50;
  margin-bottom: 4px;
  font-weight: 500;
}

.workflow-description {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
  line-height: 1.4;
}

.workflow-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
}

.workflow-status {
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
}

.workflow-status.active {
  background-color: #f0f9ff;
  color: #67c23a;
}

.workflow-status.inactive {
  background-color: #fef0f0;
  color: #f56c6c;
}

.workflow-time {
  color: #909399;
}

.workflow-action {
  color: #409eff;
}

.empty-state {
  text-align: center;
  padding: 40px 0;
  color: #909399;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}



/* 响应式设计 */
@media (max-width: 1200px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-content {
    padding: 16px;
  }
  
  .welcome-card {
    flex-direction: column;
    text-align: center;
  }
  
  .welcome-illustration {
    margin-left: 0;
    margin-top: 20px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
}

/* 滚动条样式 */
.workflow-list::-webkit-scrollbar {
  width: 4px;
}

.workflow-list::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.workflow-list::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 2px;
}

.workflow-list::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style>