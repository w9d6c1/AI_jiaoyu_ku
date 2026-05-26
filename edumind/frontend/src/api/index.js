import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  },
)

export function login(username, password) {
  return api.post('/auth/login', { username, password })
}

export function getMe() {
  return api.get('/auth/me')
}

export function generateQuiz(params) {
  return api.post('/content/generate-quiz', params)
}

export function generateReading(params) {
  return api.post('/content/reading', params)
}

export function getMastery(knowledgeTag) {
  return api.get('/analytics/mastery', {
    params: knowledgeTag ? { knowledge_tag: knowledgeTag } : {},
  })
}

export function submitAnswer(data) {
  return api.post('/analytics/submit-answer', data)
}

export function askTutor(data) {
  return api.post('/tutor/ask', data)
}

export function getKgTopics() {
  return api.get('/kg/topics')
}

export function getRecords(params) {
  return api.get('/analytics/records', { params })
}

export default api
