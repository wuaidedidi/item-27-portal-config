import { defineStore } from 'pinia'
import { authApi } from '../api/modules'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('portal_token') || '',
    user: JSON.parse(localStorage.getItem('portal_user') || 'null'),
  }),
  getters: {
    isAuthed: (state) => Boolean(state.token),
    role: (state) => state.user?.role || '',
  },
  actions: {
    async login(payload) {
      const data = await authApi.login(payload)
      this.token = data.access_token
      this.user = data.user
      localStorage.setItem('portal_token', this.token)
      localStorage.setItem('portal_user', JSON.stringify(this.user))
    },
    async fetchMe() {
      if (!this.token) return null
      const data = await authApi.me()
      this.user = data
      localStorage.setItem('portal_user', JSON.stringify(data))
      return data
    },
    setUser(user) {
      this.user = user
      localStorage.setItem('portal_user', JSON.stringify(user))
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('portal_token')
      localStorage.removeItem('portal_user')
    },
  },
})
