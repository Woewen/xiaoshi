import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'home', component: () => import('../views/Home.vue'), meta: { title: '首页' } },
  { path: '/login', name: 'login', component: () => import('../views/Login.vue'), meta: { title: '登录' } },
  { path: '/register', name: 'register', component: () => import('../views/Register.vue'), meta: { title: '注册' } },
  { path: '/tasks/new', name: 'task-new', component: () => import('../views/PublishTask.vue'), meta: { title: '发布悬赏', requiresAuth: true } },
  { path: '/tasks/:id', name: 'task-detail', component: () => import('../views/TaskDetail.vue'), meta: { title: '任务详情' } },
  { path: '/tasks/:id/edit', name: 'task-edit', component: () => import('../views/EditTask.vue'), meta: { title: '编辑任务', requiresAuth: true } },
  { path: '/me', name: 'me', component: () => import('../views/Profile.vue'), meta: { title: '个人中心', requiresAuth: true } },
  { path: '/me/profile', name: 'me-profile', component: () => import('../views/ProfileEdit.vue'), meta: { title: '修改资料', requiresAuth: true } },
  { path: '/me/password', name: 'me-password', component: () => import('../views/Password.vue'), meta: { title: '修改密码', requiresAuth: true } },
  { path: '/me/favorites', name: 'me-favorites', component: () => import('../views/Favorites.vue'), meta: { title: '我的收藏', requiresAuth: true } },
  { path: '/me/notifications', name: 'me-notifications', component: () => import('../views/Notifications.vue'), meta: { title: '消息通知', requiresAuth: true } },
  { path: '/wallet', name: 'wallet', component: () => import('../views/Wallet.vue'), meta: { title: '我的钱包', requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('xiaoshi_token')
  if (to.meta.requiresAuth && !token) {
    next({ path: '/login', query: { redirect: to.fullPath } })
    return
  }
  document.title = `${to.meta.title || '首页'} - 校拾 · 校园悬赏互助平台`
  next()
})

export default router
