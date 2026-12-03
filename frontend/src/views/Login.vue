<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const reasonText = route.query.reason === 'expired' ? '登录已过期，请重新登录' : ''

async function submit() {
  error.value = ''
  if (!username.value.trim() || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }
  loading.value = true
  try {
    const data = await api.post('/auth/login', {
      username: username.value.trim(),
      password: password.value,
    })
    userStore.saveLogin(data)
    router.push(route.query.redirect || '/')
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-wrap">
    <div class="auth-card card">
      <div class="auth-brand">
        <span class="mark">拾</span>
        <h1>校拾</h1>
        <p>校园悬赏互助平台</p>
      </div>
      <h2>登录</h2>
      <div v-if="reasonText" class="alert info">{{ reasonText }}</div>
      <div v-if="error" class="alert error">{{ error }}</div>
      <form @submit.prevent="submit">
        <div class="field">
          <label>用户名</label>
          <input v-model="username" placeholder="请输入用户名" autocomplete="username" />
        </div>
        <div class="field">
          <label>密码</label>
          <input v-model="password" type="password" placeholder="请输入密码" autocomplete="current-password" />
        </div>
        <button class="btn primary block large" type="submit" :disabled="loading">登录</button>
      </form>
      <p class="switch">还没有账号？<RouterLink to="/register">立即注册</RouterLink></p>
    </div>
  </div>
</template>

<style scoped>
.auth-wrap { display: grid; place-items: center; padding: 20px 0; }
.auth-card { width: min(420px, 100%); padding: 30px; }
.auth-brand { text-align: center; margin-bottom: 18px; }
.mark { display: inline-grid; place-items: center; width: 44px; height: 44px; border-radius: 12px; background: var(--brand); color: #fff; font-size: 22px; font-weight: 800; }
.auth-brand h1 { margin: 8px 0 0; font-size: 22px; }
.auth-brand p { margin: 2px 0 0; color: var(--muted); font-size: 12px; }
.auth-card h2 { text-align: center; margin: 0 0 20px; }
.switch { text-align: center; margin: 18px 0 0; color: var(--muted); }
.switch a { color: var(--brand); font-weight: 600; }
</style>
