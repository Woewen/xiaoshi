<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'

const route = useRoute()
const router = useRouter()
const categories = ['代取快递', '跑腿代买', '学习互助', '生活帮忙', '其他']
const form = ref({ title: '', category: '代取快递', description: '', reward: '', location: '', deadline: '' })
const error = ref('')
const loading = ref(false)

function toInputDate(value) {
  return value ? value.replace(' ', 'T') : ''
}

onMounted(async () => {
  try {
    const task = await api.get(`/tasks/${route.params.id}`)
    form.value = {
      title: task.title,
      category: task.category,
      description: task.description,
      reward: task.reward,
      location: task.location,
      deadline: toInputDate(task.deadline),
    }
  } catch (e) {
    error.value = e.message
  }
})

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await api.put(`/tasks/${route.params.id}`, {
      ...form.value,
      reward: Number(form.value.reward),
    })
    router.push(`/tasks/${route.params.id}`)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="container narrow">
    <div class="page-head"><h1>编辑任务</h1><p>只有待接单状态的任务可以编辑。</p></div>
    <form class="card form-card" @submit.prevent="submit">
      <div v-if="error" class="alert error">{{ error }}</div>
      <div class="field"><label>任务标题</label><input v-model="form.title" maxlength="200" /></div>
      <div class="field">
        <label>分类</label>
        <select v-model="form.category"><option v-for="item in categories" :key="item" :value="item">{{ item }}</option></select>
      </div>
      <div class="field"><label>悬赏金（元）</label><input v-model="form.reward" type="number" min="0.01" step="0.01" /><span class="hint">调高补冻结差额，调低自动解冻多余部分</span></div>
      <div class="field"><label>地点</label><input v-model="form.location" maxlength="100" /></div>
      <div class="field"><label>截止时间</label><input v-model="form.deadline" type="datetime-local" /></div>
      <div class="field"><label>详细描述</label><textarea v-model="form.description" /></div>
      <button class="btn primary large block" type="submit" :disabled="loading">保存修改</button>
    </form>
  </div>
</template>

<style scoped>
.narrow { max-width: 720px; }
.form-card { padding: 24px; }
</style>
