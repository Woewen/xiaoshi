<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const router = useRouter()
const categories = ['代取快递', '跑腿代买', '学习互助', '生活帮忙', '其他']

function defaultDeadline() {
  const date = new Date()
  date.setDate(date.getDate() + 1)
  date.setHours(18, 0, 0, 0)
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

const form = ref({
  title: '',
  category: '代取快递',
  description: '',
  reward: '',
  location: '',
  deadline: defaultDeadline(),
})
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (!form.value.title.trim() || !form.value.description.trim() || !form.value.location.trim()) {
    error.value = '请填写标题、详细描述和地点'
    return
  }
  loading.value = true
  try {
    const data = await api.post('/tasks', {
      title: form.value.title.trim(),
      category: form.value.category,
      description: form.value.description.trim(),
      reward: Number(form.value.reward),
      location: form.value.location.trim(),
      deadline: form.value.deadline,
    })
    router.push(`/tasks/${data.id}`)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="container narrow">
    <div class="page-head">
      <h1>发布悬赏</h1>
      <p>悬赏金采用一口价，由你定价。发布时先从钱包冻结，确认完成后划给接单者。</p>
    </div>
    <form class="card form-card" @submit.prevent="submit">
      <div v-if="error" class="alert error">
        {{ error }}
        <RouterLink v-if="error.includes('余额不足')" to="/wallet" class="link">去模拟充值</RouterLink>
      </div>
      <div class="field">
        <label>任务标题</label>
        <input v-model="form.title" maxlength="200" placeholder="例如：帮忙取一个快递" />
      </div>
      <div class="field">
        <label>分类</label>
        <select v-model="form.category">
          <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
        </select>
      </div>
      <div class="field">
        <label>悬赏金（元）</label>
        <input v-model="form.reward" type="number" min="0.01" step="0.01" placeholder="例如：10" />
        <span class="hint">一口价，发布后冻结；只有待接单状态可以修改金额</span>
      </div>
      <div class="field">
        <label>地点</label>
        <input v-model="form.location" maxlength="100" placeholder="例如：南海校区北区快递站" />
      </div>
      <div class="field">
        <label>截止时间</label>
        <input v-model="form.deadline" type="datetime-local" />
        <span class="hint">到期仍无人接单，任务自动过期并解冻退回余额</span>
      </div>
      <div class="field">
        <label>详细描述</label>
        <textarea v-model="form.description" placeholder="写清楚要做什么、怎么交接、有什么注意事项" />
      </div>
      <button class="btn primary large block" type="submit" :disabled="loading">发布并冻结悬赏金</button>
    </form>
  </div>
</template>

<style scoped>
.narrow { max-width: 720px; }
.form-card { padding: 24px; }
.link { color: var(--brand); font-weight: 600; margin-left: 6px; }
</style>
