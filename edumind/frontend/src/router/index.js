import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../views/Login.vue'),
    },
    {
      path: '/',
      component: () => import('../views/AppLayout.vue'),
      children: [
        {
          path: '',
          name: 'Home',
          component: () => import('../views/Dashboard.vue'),
        },
        {
          path: 'dashboard',
          name: 'Dashboard',
          component: () => import('../views/Dashboard.vue'),
        },
        {
          path: 'quiz',
          name: 'Quiz',
          component: () => import('../views/QuizGenerate.vue'),
        },
        {
          path: 'analytics',
          name: 'Analytics',
          component: () => import('../views/Analytics.vue'),
        },
      ],
    },
    {
      path: '/student',
      component: () => import('../views/StudentLayout.vue'),
      redirect: '/student/ask',
      children: [
        {
          path: 'ask',
          name: 'StudentAsk',
          component: () => import('../views/StudentAsk.vue'),
        },
        {
          path: 'quiz',
          name: 'StudentQuiz',
          component: () => import('../views/StudentQuiz.vue'),
        },
        {
          path: 'wrong-book',
          name: 'StudentWrongBook',
          component: () => import('../views/StudentWrongBook.vue'),
        },
      ],
    },
  ],
})

router.beforeEach((to, _, next) => {
  const auth = useAuthStore()
  if (!auth.token) {
    if (to.name !== 'Login') {
      next({ name: 'Login' })
    } else {
      next()
    }
    return
  }
  if (to.path === '/' && auth.user?.role === 'student') {
    next('/student/ask')
  } else {
    next()
  }
})

export default router
