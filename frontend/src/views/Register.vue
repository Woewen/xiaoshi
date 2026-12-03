<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const form = ref({ username: '', password: '', confirm: '', nickname: '', phone: '' })
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (!form.value.username.trim() || !form.value.password) {
    error.value = '请输入用户名和密码'
    return
  }
  if (form.value.password.length < 6) {
    error.value = '密码至少 6 位'
    return
  }
  if (form.value.password !== form.value.confirm) {
    error.value = '两次密码不一致'
    return
  }
  loading.value = true
  try {
    const data = await api.post('/auth/register', {
      username: form.value.username.trim(),
      password: form.value.password,
      nickname: form.value.nickname.trim(),
      phone: form.value.phone.trim(),
    })
    userStore.saveLogin(data)
    router.push('/')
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
      <h2>注册</h2>
      <div v-if="error" class="alert error">{{ error }}</div>
      <form @submit.prevent="submit">
        <div class="field">
          <label>用户名 <span class="muted">（登录用）</span></label>
          <input v-model="form.username" placeholder="请输入用户名" />
        </div>
        <div class="field">
          <label>昵称 <span class="muted">（可选，默认同用户名）</span></label>
          <input v-model="form.nickname" placeholder="别人看到的名字" />
        </div>
        <div class="field">
          <label>手机号 <span class="muted">（可选）</span></label>
          <input v-model="form.phone" placeholder="选填" />
        </div>
        <div class="field">
          <label>密码</label>
          <input v-model="form.password" type="password" placeholder="至少 6 位" />
        </div>
        <div class="field">
          <label>确认密码</label>
          <input v-model="form.confirm" type="password" placeholder="再输一次密码" />
        </div>
        <button class="btn primary block large" type="submit" :disabled="loading">注册并登录</button>
      </form>
      <p class="switch">已有账号？<RouterLink to="/login">去登录</RouterLink></p>
      <p class="hint gift">新用户注册即送 100 模拟币，仅用于平台内演示，不产生真实扣款。</p>
    </div>
  </div>
</template>

<style scoped>
.auth-wrap { display: grid; place-items: center; padding: 20px 0; }
.auth-card { width: min(460px, 100%); padding: 30px; }
.auth-brand { text-align: center; margin-bottom: 18px; }
.mark { display: inline-grid; place-items: center; width: 44px; height: 44px; border-radius: 12px; background: var(--brand); color: #fff; font-size: 22px; font-weight: 800; }
.auth-brand h1 { margin: 8px 0 0; font-size: 22px; }
.auth-brand p { margin: 2px 0 0; color: var(--muted); font-size: 12px; }
.auth-card h2 { text-align: center; margin: 0 0 20px; }
.switch { text-align: center; margin: 18px 0 0; color: var(--muted); }
.switch a { color: var(--brand); font-weight: 600; }
.gift { text-align: center; margin-top: 10px; }
</style>
