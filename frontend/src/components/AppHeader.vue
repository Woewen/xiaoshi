<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const router = useRouter()

function logout() {
  userStore.logout()
  router.push('/')
}
</script>

<template>
  <header class="site-header">
    <div class="container header-inner">
      <RouterLink to="/" class="brand">
        <span class="brand-mark">拾</span>
        <span class="brand-text">
          <strong>校拾</strong>
          <small>校园悬赏互助平台</small>
        </span>
      </RouterLink>

      <nav class="nav-links">
        <RouterLink to="/">首页</RouterLink>
        <RouterLink to="/tasks/new">发布悬赏</RouterLink>
        <RouterLink to="/wallet">我的钱包</RouterLink>
        <RouterLink to="/me">个人中心</RouterLink>
      </nav>

      <div class="header-actions">
        <template v-if="userStore.isLogged">
          <span class="hello">你好，{{ userStore.user?.nickname }}</span>
          <button class="btn ghost small" @click="logout">退出</button>
        </template>
        <template v-else>
          <RouterLink class="btn ghost small" to="/login">登录</RouterLink>
          <RouterLink class="btn primary small" to="/register">注册</RouterLink>
        </template>
      </div>
    </div>
  </header>
</template>

<style scoped>
.site-header {
  position: sticky;
  top: 0;
  z-index: 60;
  background: rgba(255, 255, 255, .96);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(8px);
}
.header-inner { display: flex; align-items: center; gap: 24px; min-height: 68px; }
.brand { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.brand-mark {
  display: grid; place-items: center;
  width: 38px; height: 38px;
  border-radius: 11px;
  background: var(--brand); color: #fff;
  font-size: 19px; font-weight: 800;
}
.brand-text { display: flex; flex-direction: column; line-height: 1.2; }
.brand-text strong { font-size: 19px; letter-spacing: 1px; }
.brand-text small { font-size: 10px; color: var(--muted); }
.nav-links { display: flex; gap: 22px; margin-left: 12px; }
.nav-links a { font-size: 14px; color: #4a5060; }
.nav-links a:hover, .nav-links a.router-link-active { color: var(--brand); font-weight: 600; }
.header-actions { margin-left: auto; display: flex; align-items: center; gap: 10px; }
.hello { color: var(--muted); font-size: 13px; }
.btn.small { min-height: 34px; padding: 0 12px; font-size: 13px; }
@media (max-width: 720px) {
  .header-inner { flex-wrap: wrap; gap: 8px 12px; padding: 8px 0; }
  .nav-links { order: 3; width: 100%; justify-content: space-between; margin: 0; gap: 4px; }
  .hello { display: none; }
}
</style>
