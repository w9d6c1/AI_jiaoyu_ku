<template>
  <div>
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px">知识点掌握度分析</span>
      </template>
      <el-form :inline="true">
        <el-form-item label="知识点筛选">
          <el-input v-model="filterTag" placeholder="输入知识点名称筛选" clearable @clear="loadData" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData" :loading="loading">查 询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-if="items.length" :data="items" stripe style="width: 100%">
        <el-table-column prop="knowledge_tag" label="知识点" min-width="180" />
        <el-table-column prop="correct" label="答对" width="80" align="center" />
        <el-table-column prop="total" label="总题数" width="80" align="center" />
        <el-table-column label="掌握度" width="200" align="center">
          <template #default="{ row }">
            <el-progress
              :percentage="Math.round(row.mastery * 100)"
              :color="row.mastery >= 0.7 ? '#67c23a' : row.mastery >= 0.4 ? '#e6a23c' : '#f56c6c'"
            />
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-else description="暂无答题记录，先让学生做一些题目吧" />
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getMastery } from '../api'

const loading = ref(false)
const items = ref([])
const overallMastery = ref(null)
const filterTag = ref('')

async function loadData() {
  loading.value = true
  try {
    const res = await getMastery(filterTag.value || null)
    items.value = res.data.items || []
    overallMastery.value = res.data.overall_mastery
  } catch {
    ElMessage.error('获取学情数据失败')
  } finally {
    loading.value = false
  }
}

loadData()
</script>
