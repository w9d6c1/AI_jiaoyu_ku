<template>
  <div style="max-width: 900px; margin: 0 auto">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px">📕 错题本</span>
      </template>

      <el-form :inline="true">
        <el-form-item label="学科">
          <el-select v-model="subjectFilter" clearable placeholder="全部" style="width: 120px" @change="loadData">
            <el-option label="数学" value="math" />
            <el-option label="语文" value="chinese" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="loadData">刷新</el-button>
        </el-form-item>
      </el-form>

      <el-table v-if="records.length" :data="records" stripe style="width: 100%">
        <el-table-column label="题目" min-width="180">
          <template #default="{ row }">
            <el-tag :type="row.is_correct ? 'success' : 'danger'" size="small" style="margin-right: 6px">
              {{ row.is_correct ? '正确' : '错误' }}
            </el-tag>
            {{ row.question_id }}
          </template>
        </el-table-column>
        <el-table-column prop="subject" label="学科" width="80" align="center">
          <template #default="{ row }">
            {{ row.subject === 'math' ? '数学' : '语文' }}
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="80" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.difficulty === 'easy' ? 'success' : row.difficulty === 'medium' ? 'warning' : 'danger'">
              {{ { easy: '简单', medium: '中等', hard: '较难' }[row.difficulty] || row.difficulty }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="知识点" min-width="150">
          <template #default="{ row }">
            <el-tag v-for="tag in row.knowledge_tags" :key="tag" size="small" style="margin: 2px">{{ tag }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="submitted_at" label="时间" width="160" />
      </el-table>

      <el-empty v-else description="暂无记录，去做几道题吧！" />
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getRecords } from '../api'

const loading = ref(false)
const records = ref([])
const subjectFilter = ref('')

async function loadData() {
  loading.value = true
  try {
    const params = {}
    if (subjectFilter.value) params.subject = subjectFilter.value
    const res = await getRecords(params)
    records.value = (res.data.records || []).filter((r) => !r.is_correct)
  } catch {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

loadData()
</script>
