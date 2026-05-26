<template>
  <div>
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px">AIGC 试卷生成</span>
      </template>
      <el-form :model="form" label-width="100px">
        <el-form-item label="学科">
          <el-radio-group v-model="form.subject">
            <el-radio value="math">数学</el-radio>
            <el-radio value="chinese">语文</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="章节/主题">
          <el-input v-model="form.chapter" placeholder="如：一元一次方程" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="题型">
              <el-select v-model="form.question_type" style="width: 100%">
                <el-option label="混合" value="mixed" />
                <el-option label="选择题" value="choice" />
                <el-option label="填空题" value="blank" />
                <el-option label="解答题" value="essay" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="难度">
              <el-select v-model="form.difficulty" style="width: 100%">
                <el-option label="混合" value="mixed" />
                <el-option label="基础" value="easy" />
                <el-option label="中等" value="medium" />
                <el-option label="较难" value="hard" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="分层">
              <el-select v-model="form.tier" style="width: 100%">
                <el-option label="A (基础)" value="A" />
                <el-option label="B (提高)" value="B" />
                <el-option label="C (拓展)" value="C" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="题目数量">
          <el-slider v-model="form.count" :min="1" :max="10" show-stops :step="1" style="width: 300px" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleGenerate">
            {{ loading ? '生成中...' : '生成试卷' }}
          </el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="result" style="margin-top: 20px">
      <template #header>
        <span style="font-weight: bold">
          生成结果 - {{ result.chapter }}（{{ result.tier }} 层）
          <el-tag style="margin-left: 8px">{{ result.trace_id }}</el-tag>
        </span>
      </template>
      <div v-for="(q, i) in result.questions" :key="q.id" style="margin-bottom: 20px; padding: 16px; background: #fafafa; border-radius: 8px">
        <p>
          <strong>{{ i + 1 }}.</strong>
          <el-tag :type="q.type === 'choice' ? '' : q.type === 'blank' ? 'warning' : 'success'" size="small" style="margin: 0 8px">
            {{ { choice: '选择', blank: '填空', essay: '解答' }[q.type] || q.type }}
          </el-tag>
          <el-tag :type="q.difficulty === 'easy' ? 'success' : q.difficulty === 'medium' ? 'warning' : 'danger'" size="small">
            {{ { easy: '基础', medium: '中等', hard: '较难' }[q.difficulty] || q.difficulty }}
          </el-tag>
        </p>
        <p style="white-space: pre-wrap">{{ q.stem }}</p>
        <el-collapse>
          <el-collapse-item title="查看答案与解析" name="1">
            <p><strong>答案：</strong>{{ q.answer }}</p>
            <p><strong>解析：</strong>{{ q.explanation }}</p>
          </el-collapse-item>
        </el-collapse>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { generateQuiz } from '../api'

const loading = ref(false)
const result = ref(null)

const form = reactive({
  subject: 'math',
  chapter: '',
  question_type: 'mixed',
  difficulty: 'mixed',
  tier: 'B',
  count: 5,
})

async function handleGenerate() {
  if (!form.chapter) {
    ElMessage.warning('请输入章节或知识点')
    return
  }
  loading.value = true
  result.value = null
  try {
    const res = await generateQuiz(form)
    result.value = res.data
    ElMessage.success('生成成功')
  } catch {
    ElMessage.error('生成失败，请重试')
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.subject = 'math'
  form.chapter = ''
  form.question_type = 'mixed'
  form.difficulty = 'mixed'
  form.tier = 'B'
  form.count = 5
  result.value = null
}
</script>
