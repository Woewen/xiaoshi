<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const router = useRouter()
const form = ref({
  nickname: userStore.user?.nickname || '',
  phone: userStore.user?.phone || '',
  avatar: userStore.user?.avatar || '',
})
const error = ref('')
const message = ref('')

async function submit() {
  error.value = ''
  message.value = ''
  try {
    const updated = await api.put('/auth/profile', form.value)
    userStore.user = updated
    localStorage.setItem('xiaoshi_user', JSON.stringify(updated))
    message.value = '资料已保存'
    setTimeout(() => router.push('/me'), 600)
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div class="container narrow">
    <div class="page-head"><h1>修改资料</h1><p>头像填图片地址即可，留空则显示昵称首字。</p></div>
    <form class="card form-card" @submit.prevent="submit">
      <div v-if="error" class="alert error">{{ error }}</div>
      <div v-if="message" class="alert success">{{ message }}</div>
      <div class="field"><label>昵称</label><input v-model="form.nickname" maxlength="50" /></div>
      <div class="field"><label>手机号</label><input v-model="form.phone" maxlength="20" placeholder="选填" /></div>
      <div class="field"><label>头像地址</label><input v-model="form.avatar" placeholder="https://... （选填）" /></div>
      <button class="btn primary large block" type="submit">保存资料</button>
    </form>
  </div>
</template>

<style scoped>
.narrow { max-width: 560px; }
.form-card { padding: 24px; }
</style>
