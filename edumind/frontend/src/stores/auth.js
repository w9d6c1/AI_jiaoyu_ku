import { defineStore } from 'pinia'
import { login as apiLogin, getMe } from '../api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null'),
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    isTeacher: (state) => state.user?.role === 'teacher' || state.user?.role === 'admin',
    userName: (state) => state.user?.name || '',
  },
  actions: {
    async login(username, password) {
      const res = await apiLogin(username, password)
      this.token = res.data.access_token
      localStorage.setItem('token', this.token)
      const me = await getMe()
      this.user = me.data
      localStorage.setItem('user', JSON.stringify(this.user))
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  },
})
