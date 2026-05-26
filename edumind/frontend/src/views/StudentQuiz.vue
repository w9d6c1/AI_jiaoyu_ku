<template>
  <div style="max-width: 800px; margin: 0 auto">
    <el-card>
      <template #header>
        <span style="font-weight: bold; font-size: 16px">📝 在线做题</span>
      </template>

      <el-form :inline="true">
        <el-form-item label="学科">
          <el-radio-group v-model="subject" @change="resetQuiz">
            <el-radio-button value="math">数学</el-radio-button>
            <el-radio-button value="chinese">语文</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="章节">
          <el-input v-model="chapter" placeholder="如：一元一次方程" style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loadingQuestions" @click="loadQuestions">出题</el-button>
        </el-form-item>
      </el-form>

      <div v-if="questions.length" class="quiz-area">
        <div v-for="(q, i) in questions" :key="q.id" class="question-card">
          <p class="q-stem"><strong>{{ i + 1 }}.</strong> {{ q.stem }}</p>

          <div v-if="q.type === 'choice' && q.options" class="q-options">
            <el-radio-group v-model="answers[q.id]" class="option-group">
              <el-radio v-for="opt in q.options" :key="opt" :value="opt" class="option-item">
                {{ opt }}
              </el-radio>
            </el-radio-group>
          </div>

          <div v-else class="q-essay">
            <el-input v-model="answers[q.id]" type="textarea" :rows="2" placeholder="输入你的答案..." />
          </div>

          <div v-if="submitted" :class="['q-result', isAnswerCorrect(q, answers[q.id]) ? 'correct' : 'wrong']">
            <p v-if="isAnswerCorrect(q, answers[q.id])">✅ 正确！</p>
            <p v-else>
              ❌ 错误。
              <span v-if="q.explanation">解析：{{ q.explanation }}</span>
            </p>
          </div>
        </div>

        <el-button v-if="!submitted" type="primary" :loading="submitting" @click="submitAnswers" style="margin-top: 16px">
          提交答案
        </el-button>
        <el-button v-else type="primary" @click="resetQuiz" style="margin-top: 16px">
          再来一组
        </el-button>
      </div>

      <el-empty v-else-if="!loadingQuestions" description="点击「出题」开始做题" />
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { generateQuiz, submitAnswer } from '../api'

const subject = ref('math')
const chapter = ref('')
const questions = ref([])
const answers = reactive({})
const submitted = ref(false)
const loadingQuestions = ref(false)
const submitting = ref(false)

async function loadQuestions() {
  if (!chapter.value.trim()) {
    ElMessage.warning('请输入章节或知识点')
    return
  }
  loadingQuestions.value = true
  try {
    const res = await generateQuiz({
      subject: subject.value,
      chapter: chapter.value,
      question_type: 'mixed',
      difficulty: 'mixed',
      tier: 'B',
      count: 3,
    })
    questions.value = res.data.questions
    for (const q of questions.value) {
      answers[q.id] = ''
    }
    submitted.value = false
  } catch {
    ElMessage.error('获取题目失败')
  } finally {
    loadingQuestions.value = false
  }
}

function isAnswerCorrect(q, answer) {
  if (!answer) return false
  if (q.type === 'choice') {
    return answer.startsWith(q.answer)
  }
  return answer.trim() === q.answer.trim()
}

async function submitAnswers() {
  submitting.value = true
  try {
    for (const q of questions.value) {
      const answer = answers[q.id]
      const correct = isAnswerCorrect(q, answer)
      await submitAnswer({
        question_id: String(q.id),
        knowledge_tags: [q.stem.slice(0, 20)],
        is_correct: correct,
        subject: subject.value,
        difficulty: q.difficulty,
      })
    }
    submitted.value = true
    ElMessage.success('答案已提交')
  } catch {
    ElMessage.error('提交失败')
  } finally {
    submitting.value = false
  }
}

function resetQuiz() {
  questions.value = []
  for (const key of Object.keys(answers)) {
    delete answers[key]
  }
  submitted.value = false
}
</script>

<style scoped>
.quiz-area {
  margin-top: 16px;
}
.question-card {
  padding: 16px;
  margin-bottom: 16px;
  background: #fafafa;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
}
.q-stem {
  white-space: pre-wrap;
  margin: 0 0 12px 0;
}
.option-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.q-result {
  margin-top: 8px;
  padding: 8px 12px;
  border-radius: 6px;
}
.q-result.correct {
  background: #f0f9eb;
  color: #67c23a;
}
.q-result.wrong {
  background: #fef0f0;
  color: #f56c6c;
}
</style>
