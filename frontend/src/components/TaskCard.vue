<script setup>
import { money, statusClass } from '../utils/format'

defineProps({ task: { type: Object, required: true } })
</script>

<template>
  <RouterLink :to="`/tasks/${task.id}`" class="task-card card">
    <div class="top">
      <span class="tag">{{ task.category }}</span>
      <span class="status-badge" :class="statusClass(task.status)">{{ task.status_text }}</span>
    </div>
    <h3>{{ task.title }}</h3>
    <p class="desc">{{ task.description }}</p>
    <div class="meta">
      <span>{{ task.location }}</span>
      <span>截止 {{ task.deadline }}</span>
    </div>
    <div class="bottom">
      <span class="reward">{{ money(task.reward) }}</span>
      <span class="muted">{{ task.views }} 次浏览</span>
    </div>
  </RouterLink>
</template>

<style scoped>
.task-card { display: block; padding: 16px 18px; transition: transform .15s ease, box-shadow .15s ease; }
.task-card:hover { transform: translateY(-2px); box-shadow: 0 10px 28px rgba(30, 40, 60, .1); }
.top, .bottom { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
h3 { margin: 10px 0 6px; font-size: 16px; }
.desc { margin: 0 0 10px; color: var(--muted); font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.meta { display: flex; justify-content: space-between; gap: 12px; color: var(--muted); font-size: 12px; }
.bottom { margin-top: 12px; padding-top: 10px; border-top: 1px dashed var(--line); }
.reward { font-size: 18px; }
</style>
