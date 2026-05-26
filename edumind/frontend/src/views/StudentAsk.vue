<template>
  <div style="max-width: 800px; margin: 0 auto">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px">🤖 AI 苏格拉底答疑</span>
      </template>

      <div class="chat-box" ref="chatBoxRef">
        <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
          <div class="msg-bubble" :style="msg.role === 'assistant' ? { background: '#f0f9ff', border: '1px solid #bae6fd' } : { background: '#409eff', color: '#fff' }">
            <p class="msg-label">{{ msg.role === 'assistant' ? '思问' : '我' }}</p>
            <p style="white-space: pre-wrap; margin: 4px 0">{{ msg.content }}</p>
          </div>
        </div>
        <div v-if="loading" class="msg assistant">
          <div class="msg-bubble" style="background: #f0f9ff; border: 1px solid #bae6fd">
            <p class="msg-label">思问</p>
            <p>正在思考...</p>
          </div>
        </div>
      </div>

      <el-input
        v-model="question"
        type="textarea"
        :rows="3"
        placeholder="输入你的问题...（如：一元一次方程怎么解？）"
        style="margin-top: 16px"
        @keyup.enter.prevent="handleAsk"
      />
      <div style="margin-top: 12px; display: flex; justify-content: space-between">
        <el-radio-group v-model="subject" size="small">
          <el-radio-button value="math">数学</el-radio-button>
          <el-radio-button value="chinese">语文</el-radio-button>
        </el-radio-group>
        <el-button type="primary" :loading="loading" @click="handleAsk">提问</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { askTutor } from '../api'

const question = ref('')
const subject = ref('math')
const loading = ref(false)
const sessionId = ref(null)
const chatBoxRef = ref(null)
const messages = ref([
  { role: 'assistant', content: '你好！我是思问，你的 AI 学习助手。有什么问题需要我帮忙吗？我不会直接告诉你答案，而是通过提问引导你思考。' },
])

async function handleAsk() {
  if (!question.value.trim()) return
  const q = question.value
  messages.value.push({ role: 'user', content: q })
  question.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const res = await askTutor({ question: q, subject: subject.value, session_id: sessionId.value })
    const data = res.data
    sessionId.value = data.session_id
    messages.value.push({ role: 'assistant', content: data.reply })
  } catch {
    ElMessage.error('请求失败，请重试')
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function scrollToBottom() {
  nextTick(() => {
    const el = chatBoxRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}
</script>

<style scoped>
.chat-box {
  height: 400px;
  overflow-y: auto;
  padding: 8px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background: #fafafa;
}
.msg {
  margin-bottom: 12px;
}
.msg.user {
  text-align: right;
}
.msg-bubble {
  display: inline-block;
  max-width: 80%;
  padding: 8px 14px;
  border-radius: 12px;
  text-align: left;
}
.msg-label {
  font-size: 12px;
  color: #909399;
  margin: 0 0 2px 0;
}
</style>
