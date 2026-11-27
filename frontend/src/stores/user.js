import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authApi } from '../api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('lab_token') || '')
  const user = ref(JSON.parse(localStorage.getItem('lab_user') || 'null'))

  async function login(username, password) {
    const res = await authApi.login({ username, password })
    token.value = res.access_token
    user.value = res.user
    localStorage.setItem('lab_token', res.access_token)
    localStorage.setItem('lab_user', JSON.stringify(res.user))
    return res.user
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('lab_token')
    localStorage.removeItem('lab_user')
  }

  const isAdmin = () => user.value?.role === 'admin'

  return { token, user, login, logout, isAdmin }
})
