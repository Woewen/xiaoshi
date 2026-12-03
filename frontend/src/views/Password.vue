<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const form = ref({ old_password: '', new_password: '', confirm: '' })
const error = ref('')

async function submit() {
  error.value = ''
  if (form.value.new_password !== form.value.confirm) {
    error.value = '两次输入的新密码不一致'
    return
  }
  try {
    await api.put('/auth/password', {
      old_password: form.value.old_password,
      new_password: form.value.new_password,
    })
    userStore.logout()
    router.push('/login')
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div class="container narrow">
    <div class="page-head"><h1>修改密码</h1><p>修改成功后需要重新登录。</p></div>
    <form class="card form-card" @submit.prevent="submit">
      <div v-if="error" class="alert error">{{ error }}</div>
      <div class="field"><label>旧密码</label><input v-model="form.old_password" type="password" /></div>
      <div class="field"><label>新密码</label><input v-model="form.new_password" type="password" placeholder="至少 6 位" /></div>
      <div class="field"><label>确认新密码</label><input v-model="form.confirm" type="password" /></div>
      <button class="btn primary large block" type="submit">修改密码</button>
    </form>
  </div>
</template>

<style scoped>
.narrow { max-width: 560px; }
.form-card { padding: 24px; }
</style>
