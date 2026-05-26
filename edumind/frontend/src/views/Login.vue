<template>
  <div class="login-container">
    <el-card class="login-card">
      <h2 class="login-title">EduMind 智能学习平台</h2>
      <div>
        <div style="margin-bottom: 18px">
          <el-input v-model="username" placeholder="用户名" :prefix-icon="User" />
        </div>
        <div style="margin-bottom: 18px">
          <el-input v-model="password" type="password" placeholder="密码" :prefix-icon="Lock" show-password @keyup.enter="handleLogin" />
        </div>
        <div>
          <el-button type="primary" :loading="loading" class="login-btn" @click="handleLogin">
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </div>
      </div>
      <p v-if="error" style="color: #f56c6c; text-align: center; margin-top: 12px">{{ error }}</p>
      <p style="color: #909399; font-size: 12px; text-align: center; margin-top: 12px">
        教师: teacher1 / 学生: student1 / 密码: pass123
      </p>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { User, Lock } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const username = ref('teacher1')
const password = ref('pass123')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  if (!username.value || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await auth.login(username.value, password.value)
    const target = auth.user?.role === 'student' ? '/student/ask' : '/dashboard'
    window.location.href = target
  } catch (e) {
    error.value = '用户名或密码错误'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 400px;
}
.login-title {
  text-align: center;
  margin-bottom: 24px;
  color: #303133;
}
.login-btn {
  width: 100%;
}
.login-error {
  color: #f56c6c;
  text-align: center;
  margin: 0;
}
</style>
