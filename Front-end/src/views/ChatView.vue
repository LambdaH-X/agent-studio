<template>
  <Layout :userInfo="userStore.userInfo">
    <div class="chat-page">
      <!-- 左侧工作流选择 -->
      <div class="workflow-sidebar">
        <div class="sidebar-header">
          <h3>选择工作流</h3>
        </div>
        <div class="workflow-list">
          <div
            v-for="workflow in workflows"
            :key="workflow.id"
            :class="['workflow-item', { active: selectedWorkflow?.id === workflow.id }]"
            @click="selectWorkflow(workflow)"
          >
            <div class="workflow-avatar">{{ workflow.name?.charAt(0) || 'W' }}</div>
            <div class="workflow-info">
              <div class="workflow-name">{{ workflow.name }}</div>
              <div class="workflow-type">{{ workflow.type || '通用' }}</div>
            </div>
          </div>
          <div v-if="workflows.length === 0" class="no-workflows">
            暂无可用的工作流
          </div>
        </div>
      </div>

      <!-- 右侧聊天区域 -->
      <div class="chat-main">
        <template v-if="selectedWorkflow">
          <!-- 聊天头部 -->
          <div class="chat-header">
            <div class="current-workflow">
              <div class="workflow-avatar">{{ selectedWorkflow.name?.charAt(0) || 'W' }}</div>
              <div>
                <div class="workflow-name">{{ selectedWorkflow.name }}</div>
                <div class="workflow-desc">{{ selectedWorkflow.description || '工作流助手' }}</div>
              </div>
            </div>
            <el-button size="small" @click="clearMessages">清空对话</el-button>
          </div>

          <!-- 消息列表 -->
          <div class="messages-container" ref="messagesContainer">
            <div v-if="messages.length === 0" class="empty-chat">
              <el-icon size="48"><ChatDotRound /></el-icon>
              <p>开始与 {{ selectedWorkflow.name }} 对话吧！</p>
            </div>
            <div
              v-for="(msg, index) in messages"
              :key="index"
              :class="['message', msg.role]"
            >
              <div class="message-avatar">
                {{ msg.role === 'user' ? '我' : selectedWorkflow.name?.charAt(0) }}
              </div>
              <div class="message-content">
                <div class="message-text">{{ msg.content }}</div>
                <div class="message-time">{{ formatTime(msg.timestamp) }}</div>
              </div>
            </div>
            <div v-if="loading" class="message assistant">
              <div class="message-avatar">{{ selectedWorkflow.name?.charAt(0) }}</div>
              <div class="message-content">
                <div class="message-text typing">正在思考中...</div>
              </div>
            </div>
          </div>

          <!-- 输入区域 -->
          <div class="input-area">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="2"
              placeholder="输入消息，按Enter发送..."
              @keydown.enter.exact.prevent="sendMessage"
              :disabled="loading"
            />
            <el-button
              type="primary"
              @click="sendMessage"
              :loading="loading"
              :disabled="!inputMessage.trim()"
            >
              发送
            </el-button>
          </div>
        </template>

        <!-- 未选择工作流时的提示 -->
        <div v-else class="no-workflow-selected">
          <el-icon size="64"><ChatDotRound /></el-icon>
          <h2>请选择一个工作流开始对话</h2>
          <p>从左侧列表选择一个工作流，即可开始聊天</p>
        </div>
      </div>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound } from '@element-plus/icons-vue'
import Layout from '../components/Layout.vue'
import { useUserStore } from '../stores/userStore'
import { getWorkflows } from '../api/workflow'
import agentChatService from '../api/agentChat'

const userStore = useUserStore()

// 数据
const workflows = ref([])
const selectedWorkflow = ref(null)
const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const messagesContainer = ref(null)

// 本地存储相关（按工作流分别保存聊天历史）
const STORAGE_PREFIX = 'workflow_chat_history_'

const getStorageKey = (workflowId) => {
  if (!workflowId) return null
  return `${STORAGE_PREFIX}${workflowId}`
}

const loadMessagesFromStorage = (workflowId) => {
  const key = getStorageKey(workflowId)
  if (!key) return
  try {
    const raw = localStorage.getItem(key)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) {
        messages.value = parsed
        // 恢复后滚动到底部
        nextTick(() => {
          if (messagesContainer.value) {
            messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
          }
        })
        return
      }
    }
    // 没有历史或解析失败时，重置为空
    messages.value = []
  } catch (e) {
    console.error('加载聊天历史失败:', e)
    messages.value = []
  }
}

const saveMessagesToStorage = () => {
  if (!selectedWorkflow.value) return
  const key = getStorageKey(selectedWorkflow.value.id)
  if (!key) return
  try {
    localStorage.setItem(key, JSON.stringify(messages.value))
  } catch (e) {
    console.error('保存聊天历史失败:', e)
  }
}

// 获取工作流列表
const fetchWorkflows = async () => {
  try {
    const response = await getWorkflows()
    workflows.value = response.data || response || []
  } catch (error) {
    console.error('获取工作流列表失败:', error)
    ElMessage.error('获取工作流列表失败')
  }
}

// 选择工作流
const selectWorkflow = (workflow) => {
  if (selectedWorkflow.value?.id !== workflow.id) {
    selectedWorkflow.value = workflow
    loadMessagesFromStorage(workflow.id)
    console.log('选择工作流:', workflow.name)
  }
}

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value || !selectedWorkflow.value) return

  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''

  // 添加用户消息
  messages.value.push({
    role: 'user',
    content: userMessage,
    timestamp: new Date()
  })
  saveMessagesToStorage()

  scrollToBottom()
  loading.value = true

  try {
    // 构建历史消息
    const historyMessages = messages.value.map(m => ({
      role: m.role,
      content: m.content
    }))

    // 调用API
    const response = await agentChatService.sendMessage(
      selectedWorkflow.value.id,
      null,
      historyMessages
    )

    // 添加AI响应
    if (response.data?.response) {
      messages.value.push({
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date()
      })
      saveMessagesToStorage()
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败，请稍后重试')
    // 添加错误消息
    messages.value.push({
      role: 'assistant',
      content: '抱歉，发生了错误，请稍后重试。',
      timestamp: new Date()
    })
    saveMessagesToStorage()
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

// 清空消息
const clearMessages = () => {
  messages.value = []
  if (selectedWorkflow.value) {
    const key = getStorageKey(selectedWorkflow.value.id)
    if (key) {
      try {
        localStorage.removeItem(key)
      } catch (e) {
        console.error('清理聊天历史失败:', e)
      }
    }
  }
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// 格式化时间
const formatTime = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

onMounted(async () => {
  if (!userStore.initialized) {
    await userStore.initializeUserInfo()
  }
  await fetchWorkflows()
})
</script>


<style scoped>
.chat-page {
  display: flex;
  height: calc(100vh - 64px);
  background-color: #f5f7fa;
}

/* 左侧侧边栏 */
.workflow-sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #e4e7ed;
}

.sidebar-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.workflow-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.workflow-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 4px;
}

.workflow-item:hover {
  background-color: #f5f7fa;
}

.workflow-item.active {
  background-color: #ecf5ff;
  border: 1px solid #409eff;
}

.workflow-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #409eff, #67c23a);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 16px;
  margin-right: 12px;
  flex-shrink: 0;
}

.workflow-info {
  flex: 1;
  overflow: hidden;
}

.workflow-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.workflow-type {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.no-workflows {
  text-align: center;
  color: #909399;
  padding: 24px;
}

/* 右侧聊天区域 */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid #e4e7ed;
}

.current-workflow {
  display: flex;
  align-items: center;
}

.current-workflow .workflow-avatar {
  margin-right: 12px;
}

.current-workflow .workflow-name {
  font-size: 16px;
  font-weight: 600;
}

.current-workflow .workflow-desc {
  font-size: 12px;
  color: #909399;
}

/* 消息区域 */
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  background-color: #f9fafb;
}

.empty-chat {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
}

.empty-chat p {
  margin-top: 16px;
  font-size: 14px;
}

.message {
  display: flex;
  margin-bottom: 24px;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message.user {
  flex-direction: row-reverse;
}

.message .message-avatar {
  width: 36px;
  height: 36px;
  font-size: 14px;
}

.message.user .message-avatar {
  background: linear-gradient(135deg, #67c23a, #409eff);
  margin-left: 12px;
  margin-right: 0;
}

.message-content {
  max-width: 70%;
}

.message-text {
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
  white-space: pre-wrap;
}

.message.user .message-text {
  background-color: #409eff;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-text {
  background-color: #fff;
  color: #303133;
  border: 1px solid #e4e7ed;
  border-bottom-left-radius: 4px;
}

.message-time {
  font-size: 11px;
  color: #909399;
  margin-top: 4px;
  text-align: right;
}

.message.user .message-time {
  text-align: left;
}

.typing {
  color: #909399 !important;
}

/* 输入区域 */
.input-area {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #e4e7ed;
  background: #fff;
}

.input-area .el-textarea {
  flex: 1;
}

.input-area .el-button {
  align-self: flex-end;
  height: 52px;
  width: 80px;
}

/* 未选择工作流提示 */
.no-workflow-selected {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
}

.no-workflow-selected h2 {
  margin-top: 24px;
  font-size: 20px;
  color: #606266;
}

.no-workflow-selected p {
  margin-top: 8px;
  font-size: 14px;
}
</style>