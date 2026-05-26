<template>
  <el-container style="height: 100vh">
    <el-aside width="220px">
      <el-menu
        :router="true"
        :default-active="route.path"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <div class="aside-title">EduMind</div>
        <el-menu-item index="/student/ask">
          <el-icon><ChatDotSquare /></el-icon>
          <span>AI 提问</span>
        </el-menu-item>
        <el-menu-item index="/student/quiz">
          <el-icon><Edit /></el-icon>
          <span>做题</span>
        </el-menu-item>
        <el-menu-item index="/student/wrong-book">
          <el-icon><WarningFilled /></el-icon>
          <span>错题本</span>
        </el-menu-item>
        <el-divider style="border-color: #1f2d3d; margin: 8px 0" />
        <el-menu-item index="/login" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon>
          <span>退出登录</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="student-header">
        <span>欢迎，{{ auth.userName }}</span>
        <el-tag size="small" type="success">学生</el-tag>
      </el-header>
      <el-main class="student-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.aside-title {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-size: 20px;
  font-weight: bold;
  letter-spacing: 2px;
}
.student-header {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 24px;
  color: #606266;
}
.student-main {
  background: #f0f2f5;
  min-height: calc(100vh - 60px);
}
</style>
