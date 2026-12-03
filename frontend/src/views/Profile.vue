<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { money, statusClass } from '../utils/format'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const router = useRouter()
const tab = ref('published')
const published = ref([])
const accepted = ref([])
const loading = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  try {
    const [a, b] = await Promise.all([
      api.get('/tasks/my/published'),
      api.get('/tasks/my/accepted'),
    ])
    published.value = a.list
    accepted.value = b.list
    await userStore.refresh()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function logout() {
  userStore.logout()
  router.push('/')
}

onMounted(load)
</script>

<template>
  <div class="container">
    <div v-if="error" class="alert error">{{ error }}</div>

    <section class="card profile-card">
      <div class="avatar">{{ (userStore.user?.nickname || '用').charAt(0) }}</div>
      <div class="basic">
        <h1>{{ userStore.user?.nickname }}</h1>
        <div class="muted">账号：{{ userStore.user?.username }}</div>
        <div class="stats">
          <span>信誉分 <strong>{{ userStore.user?.credit }}</strong></span>
          <span>钱包余额 <strong class="reward">{{ money(userStore.user?.balance) }}</strong></span>
          <span>冻结 <strong>{{ money(userStore.user?.frozen) }}</strong></span>
        </div>
      </div>
      <RouterLink class="btn ghost" to="/wallet">查看钱包</RouterLink>
    </section>

    <section class="card tasks-card">
      <div class="tabs">
        <button :class="{ active: tab === 'published' }" @click="tab = 'published'">我的发布 <span>{{ published.length }}</span></button>
        <button :class="{ active: tab === 'accepted' }" @click="tab = 'accepted'">我的接单 <span>{{ accepted.length }}</span></button>
      </div>
      <div v-if="loading" class="loading">加载中…</div>
      <div v-else-if="(tab === 'published' ? published : accepted).length" class="task-list">
        <RouterLink
          v-for="task in (tab === 'published' ? published : accepted)"
          :key="task.id"
          :to="`/tasks/${task.id}`"
          class="task-row"
        >
          <span class="tag">{{ task.category }}</span>
          <strong>{{ task.title }}</strong>
          <span class="muted">{{ task.updated_at }}</span>
          <span class="status-badge" :class="statusClass(task.status)">{{ task.status_text }}</span>
          <span class="reward">{{ money(task.reward) }}</span>
        </RouterLink>
      </div>
      <div v-else class="empty">{{ tab === 'published' ? '还没有发布过任务' : '还没有接过任务' }}</div>
    </section>

    <section class="card menu-card">
      <h2 class="section-title">功能菜单</h2>
      <div class="menu-grid">
        <RouterLink to="/me/profile" class="menu-item"><span class="menu-mark">资</span><span><strong>修改资料</strong><small>昵称、手机号、头像</small></span></RouterLink>
        <RouterLink to="/me/password" class="menu-item"><span class="menu-mark">密</span><span><strong>修改密码</strong><small>更新登录密码</small></span></RouterLink>
        <RouterLink to="/me/favorites" class="menu-item"><span class="menu-mark">藏</span><span><strong>我的收藏</strong><small>查看收藏的任务</small></span></RouterLink>
        <RouterLink to="/me/notifications" class="menu-item"><span class="menu-mark">息</span><span><strong>消息通知</strong><small>内测版功能说明</small></span></RouterLink>
      </div>
      <div class="settings">
        <span class="muted">设置</span>
        <button class="btn danger" @click="logout">退出登录</button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.profile-card { display: flex; align-items: center; gap: 18px; padding: 22px; margin-bottom: 18px; }
.avatar { display: grid; place-items: center; width: 68px; height: 68px; border-radius: 20px; background: var(--brand-soft); color: var(--brand-dark); font-size: 28px; font-weight: 800; flex-shrink: 0; }
.basic h1 { margin: 0 0 2px; font-size: 22px; }
.stats { display: flex; gap: 18px; margin-top: 10px; flex-wrap: wrap; font-size: 13px; }
.stats strong { font-size: 15px; }
.profile-card > .btn { margin-left: auto; }
.tasks-card, .menu-card { padding: 20px; margin-bottom: 18px; }
.tabs { display: flex; gap: 8px; border-bottom: 1px solid var(--line); margin-bottom: 10px; }
.tabs button { border: none; background: transparent; padding: 10px 18px; font-size: 15px; font-weight: 600; color: var(--muted); border-bottom: 3px solid transparent; }
.tabs button.active { color: var(--brand); border-bottom-color: var(--brand); }
.tabs span { font-size: 12px; color: var(--muted); }
.task-row { display: flex; align-items: center; gap: 12px; padding: 12px 4px; border-bottom: 1px dashed var(--line); font-size: 13px; }
.task-row:last-child { border-bottom: none; }
.task-row strong { flex: 1; }
.task-row .reward { min-width: 70px; text-align: right; }
.menu-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.menu-item { display: flex; align-items: center; gap: 10px; padding: 14px; border: 1px solid var(--line); border-radius: 10px; }
.menu-item:hover { border-color: var(--brand); }
.menu-mark { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 9px; background: var(--brand-soft); color: var(--brand-dark); font-weight: 700; }
.menu-item span:last-child { display: flex; flex-direction: column; }
.menu-item small { color: var(--muted); font-size: 11px; }
.settings { display: flex; justify-content: space-between; align-items: center; margin-top: 20px; padding-top: 16px; border-top: 1px solid var(--line); }
@media (max-width: 860px) { .menu-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 720px) { .profile-card { flex-wrap: wrap; } .profile-card > .btn { margin-left: 0; } .task-row { flex-wrap: wrap; } }
</style>
