import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import api from '../api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('xiaoshi_token') || '')
  const user = ref(JSON.parse(localStorage.getItem('xiaoshi_user') || 'null'))
  const isLogged = computed(() => !!token.value)

  function saveLogin(data) {
    token.value = data.token
    user.value = data.user
    localStorage.setItem('xiaoshi_token', data.token)
    localStorage.setItem('xiaoshi_user', JSON.stringify(data.user))
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('xiaoshi_token')
    localStorage.removeItem('xiaoshi_user')
  }

  async function refresh() {
    const me = await api.get('/auth/me')
    user.value = me
    localStorage.setItem('xiaoshi_user', JSON.stringify(me))
    return me
  }

  return { token, user, isLogged, saveLogin, logout, refresh }
})
