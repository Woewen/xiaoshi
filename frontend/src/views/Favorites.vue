<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'
import { money, statusClass } from '../utils/format'

const list = ref([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const data = await api.get('/favorites')
    list.value = data.list
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="container">
    <div class="page-head"><h1>我的收藏</h1><p>收藏的任务会保存在这里，可以在个人中心随时查看。</p></div>
    <div v-if="error" class="alert error">{{ error }}</div>
    <div v-if="loading" class="loading card">加载中…</div>
    <div v-else-if="list.length" class="card list">
      <RouterLink v-for="task in list" :key="task.id" :to="`/tasks/${task.id}`" class="row">
        <span class="tag">{{ task.category }}</span>
        <strong>{{ task.title }}</strong>
        <span class="status-badge" :class="statusClass(task.status)">{{ task.status_text }}</span>
        <span class="reward">{{ money(task.reward) }}</span>
      </RouterLink>
    </div>
    <div v-else class="empty card">还没有收藏任何任务</div>
  </div>
</template>

<style scoped>
.list { padding: 6px 18px; }
.row { display: flex; align-items: center; gap: 14px; padding: 14px 0; border-bottom: 1px dashed var(--line); }
.row:last-child { border-bottom: none; }
.row strong { flex: 1; }
</style>
