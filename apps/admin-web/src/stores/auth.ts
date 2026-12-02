import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import http from '@/utils/http'

export type UserInfo = {
  id: number
  username: string
  role: string
  isActive: boolean
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('rs_token') || '')
  const user = ref<UserInfo | null>(
    localStorage.getItem('rs_user') ? JSON.parse(localStorage.getItem('rs_user') as string) : null,
  )

  const isLogin = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  async function login(username: string, password: string) {
    const { data } = await http.post('/auth/login', { username, password })
    token.value = data.accessToken
    user.value = data.user
    localStorage.setItem('rs_token', token.value)
    localStorage.setItem('rs_user', JSON.stringify(user.value))
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('rs_token')
    localStorage.removeItem('rs_user')
  }

  return { token, user, isLogin, isAdmin, login, logout }
})
