<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import { money, statusClass } from '../utils/format'
import { useUserStore } from '../stores/user'
import StarRating from '../components/StarRating.vue'
import CommentList from '../components/CommentList.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const task = ref(null)
const comments = ref([])
const reviews = ref([])
const commentText = ref('')
const reviewStars = ref(5)
const reviewContent = ref('')
const message = ref('')
const error = ref('')
const busy = ref(false)

const me = computed(() => userStore.user?.id || 0)
const isMine = computed(() => !!task.value && me.value === task.value.publisher_id)
const isAccepter = computed(() => !!task.value && me.value === task.value.accepter_id)
const involved = computed(() => isMine.value || isAccepter.value)
const myReview = computed(() => reviews.value.find((item) => item.reviewer_id === me.value))
const reviewTarget = computed(() => (isMine.value ? task.value?.accepter_id : task.value?.publisher_id))
const statusIndex = computed(() => ['pending', 'accepted', 'confirming', 'completed'].indexOf(task.value?.status))

const primary = computed(() => {
  if (!task.value || !userStore.isLogged) return null
  const status = task.value.status
  if (status === 'pending' && !isMine.value) return { label: '立即接单', action: accept }
  if (status === 'accepted' && isAccepter.value) return { label: '提交完成', action: complete }
  if (status === 'confirming' && isMine.value) return { label: '确认完成', action: confirm }
  if (status === 'completed' && involved.value && !myReview.value) return { label: '去评价', action: () => document.getElementById('review-box')?.scrollIntoView({ behavior: 'smooth' }) }
  return null
})

async function load() {
  error.value = ''
  try {
    const [detail, commentData, reviewData] = await Promise.all([
      api.get(`/tasks/${route.params.id}`),
      api.get(`/tasks/${route.params.id}/comments`),
      api.get(`/tasks/${route.params.id}/reviews`),
    ])
    task.value = detail
    comments.value = commentData.list
    reviews.value = reviewData.list
  } catch (e) {
    error.value = e.message
  }
}

async function run(fn, successText) {
  busy.value = true
  message.value = ''
  error.value = ''
  try {
    await fn()
    message.value = successText
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

function requireLogin() {
  if (!userStore.isLogged) {
    router.push({ path: '/login', query: { redirect: route.fullPath } })
    return false
  }
  return true
}

function accept() { if (requireLogin()) run(() => api.post(`/tasks/${task.value.id}/accept`), '接单成功，任务已进入进行中') }
function complete() { run(() => api.post(`/tasks/${task.value.id}/complete`), '已提交完成，等待发布者确认') }
function confirm() { run(() => api.post(`/tasks/${task.value.id}/confirm`), '确认完成，悬赏金已划转给接单者') }
function cancelTask() { run(() => api.post(`/tasks/${task.value.id}/cancel`), '任务已取消，冻结金额已退回') }
function cancelAccept() { run(() => api.post(`/tasks/${task.value.id}/cancel-accept`), '已取消接单，冻结金额已退回发布者') }

async function toggleFavorite() {
  if (!requireLogin()) return
  try {
    if (task.value.favorited) {
      await api.delete(`/tasks/${task.value.id}/favorite`)
      task.value.favorited = false
      message.value = '已取消收藏'
    } else {
      await api.post(`/tasks/${task.value.id}/favorite`)
      task.value.favorited = true
      message.value = '收藏成功'
    }
  } catch (e) {
    error.value = e.message
  }
}

async function sendComment() {
  if (!requireLogin()) return
  if (!commentText.value.trim()) { error.value = '留言内容不能为空'; return }
  try {
    await api.post(`/tasks/${task.value.id}/comments`, { content: commentText.value.trim() })
    commentText.value = ''
    message.value = '留言成功'
    await load()
  } catch (e) {
    error.value = e.message
  }
}

function reply(comment) {
  commentText.value = `@${comment.user?.nickname || '用户'} `
  document.getElementById('comment-input')?.focus()
}

async function sendReview() {
  try {
    await api.post(`/tasks/${task.value.id}/reviews`, {
      stars: reviewStars.value,
      content: reviewContent.value.trim(),
      to_user_id: reviewTarget.value,
    })
    reviewContent.value = ''
    message.value = '评价成功'
    await load()
  } catch (e) {
    error.value = e.message
  }
}

onMounted(load)
watch(() => route.params.id, load)
</script>

<template>
  <template v-if="task">
  <div class="container detail-page">
    <div v-if="message" class="alert success">{{ message }}</div>
    <div v-if="error" class="alert error">{{ error }}</div>

    <div class="detail-grid">
      <div class="main card">
        <div class="head">
          <span class="tag">{{ task.category }}</span>
          <span class="status-badge" :class="statusClass(task.status)">{{ task.status_text }}</span>
        </div>
        <h1>{{ task.title }}</h1>
        <div class="sub">
          <span class="reward">{{ money(task.reward) }}</span>
          <span class="muted">发布于 {{ task.created_at }}</span>
          <span class="muted">{{ task.views }} 次浏览</span>
        </div>

        <div class="info-row">
          <div><span class="muted">地点</span><strong>{{ task.location }}</strong></div>
          <div><span class="muted">截止时间</span><strong>{{ task.deadline }}</strong></div>
          <div>
            <span class="muted">接单者</span>
            <strong>{{ task.accepter?.nickname || '暂无' }}</strong>
          </div>
        </div>

        <h3>任务详情</h3>
        <p class="description">{{ task.description }}</p>

        <div class="publisher card">
          <span class="avatar">{{ (task.publisher?.nickname || '用').charAt(0) }}</span>
          <div>
            <strong>{{ task.publisher?.nickname }}</strong>
            <div class="muted">发布者 · 账号 {{ task.publisher?.username }}</div>
          </div>
          <button class="btn ghost" @click="toggleFavorite">
            {{ task.favorited ? '取消收藏' : '收藏任务' }}
          </button>
        </div>

        <div class="secondary-actions">
          <RouterLink v-if="isMine && task.status === 'pending'" :to="`/tasks/${task.id}/edit`" class="btn" @click.prevent="router.push(`/tasks/${task.id}/edit`)">编辑任务</RouterLink>
          <button v-if="isMine && task.status === 'pending'" class="btn danger" :disabled="busy" @click="cancelTask">取消任务</button>
          <button v-if="isAccepter && task.status === 'accepted'" class="btn danger" :disabled="busy" @click="cancelAccept">取消接单</button>
        </div>

        <section class="comments">
          <h3>留言区 <small class="muted">{{ comments.length }} 条</small></h3>
          <CommentList :comments="comments" :current-user-id="me" :publisher-id="task.publisher_id" @reply="reply" />
          <div class="comment-form">
            <input id="comment-input" v-model="commentText" placeholder="写下你的留言，发布者可以回复" @keyup.enter="sendComment" />
            <button class="btn primary" @click="sendComment">发送留言</button>
          </div>
        </section>

        <section class="reviews">
          <h3>评价 <small class="muted">{{ reviews.length }} 条</small></h3>
          <div v-for="review in reviews" :key="review.id" class="review-item">
            <strong>{{ review.reviewer?.nickname }}</strong>
            <span class="stars-text">{{ review.stars }} 星</span>
            <span class="muted">{{ review.created_at }}</span>
            <p>{{ review.content || '该用户未填写文字评价' }}</p>
          </div>
          <div v-if="task.status === 'completed' && involved" id="review-box" class="card review-box">
            <div v-if="myReview" class="hint">你已经评价过这个任务了。</div>
            <template v-else>
              <strong>给对方评价</strong>
              <StarRating v-model="reviewStars" />
              <textarea v-model="reviewContent" placeholder="说说这次合作怎么样（选填）" />
              <button class="btn primary" @click="sendReview">提交评价</button>
            </template>
          </div>
        </section>
      </div>

      <aside class="side card">
        <h3>任务状态</h3>
        <div class="status-flow">
          <span
            v-for="(step, index) in ['待接单', '进行中', '待确认', '已完成']"
            :key="step"
            :class="{ done: statusIndex >= 0 && index < statusIndex, current: index === statusIndex }"
          >{{ step }}</span>
        </div>
        <p class="hint">任务状态会随接单进度自动更新，刷新页面即可看到最新状态。</p>
        <div class="side-user">
          <span class="avatar">{{ (task.publisher?.nickname || '用').charAt(0) }}</span>
          <div><strong>{{ task.publisher?.nickname }}</strong><div class="muted">发布者</div></div>
        </div>
        <RouterLink class="btn ghost block" to="/">返回任务列表</RouterLink>
      </aside>
    </div>

  </div>

  <div v-if="primary || (isAccepter && task?.status === 'accepted')" class="bottom-action">
    <button v-if="isAccepter && task?.status === 'accepted'" class="btn danger" :disabled="busy" @click="cancelAccept">取消接单</button>
    <button v-if="primary" class="btn primary large" :disabled="busy" @click="primary.action()">{{ primary.label }}</button>
  </div>
  </template>
  <div v-else-if="error" class="container"><div class="empty card">{{ error }}</div></div>
  <div v-else class="container"><div class="loading card">正在加载任务详情…</div></div>
</template>

<style scoped>
.detail-page { padding-bottom: 90px; }
.detail-grid { display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: 18px; align-items: start; }
.main { padding: 24px; }
.head { display: flex; gap: 10px; align-items: center; }
h1 { margin: 12px 0 6px; font-size: 25px; }
.sub { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
.sub .reward { font-size: 22px; }
.info-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 20px 0; padding: 14px; background: #fafbfc; border-radius: 10px; }
.info-row div { display: flex; flex-direction: column; }
h3 { margin: 24px 0 10px; font-size: 16px; }
.description { white-space: pre-wrap; line-height: 1.9; }
.publisher { display: flex; align-items: center; gap: 12px; padding: 14px; margin-top: 20px; box-shadow: none; }
.avatar { display: grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; background: var(--brand-soft); color: var(--brand-dark); font-weight: 700; }
.publisher .btn { margin-left: auto; }
.secondary-actions { display: flex; gap: 10px; margin-top: 14px; }
.comment-form { display: flex; gap: 10px; margin-top: 16px; }
.comment-form input { flex: 1; padding: 10px 12px; border: 1px solid var(--line); border-radius: 9px; }
.review-item { padding: 12px 0; border-bottom: 1px dashed var(--line); font-size: 13px; }
.review-item p { margin: 4px 0 0; }
.stars-text { color: #f5a623; margin-left: 8px; }
.review-box { padding: 16px; margin-top: 16px; box-shadow: none; display: flex; flex-direction: column; gap: 10px; }
.review-box textarea { width: 100%; padding: 10px; border: 1px solid var(--line); border-radius: 9px; }
.review-box .btn { align-self: flex-start; }
.side { padding: 20px; position: sticky; top: 88px; }
.status-flow { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0; }
.status-flow span { padding: 4px 8px; border-radius: 6px; background: #f2f3f6; color: var(--muted); font-size: 12px; }
.status-flow span.done { background: #e6f6ee; color: var(--completed); }
.status-flow span.current { outline: 2px solid var(--brand); }
.side-user { display: flex; align-items: center; gap: 10px; margin: 18px 0; }
.bottom-action { position: fixed; bottom: 0; left: 0; right: 0; z-index: 55; display: flex; justify-content: flex-end; gap: 10px; padding: 12px max(16px, calc((100% - 1120px) / 2)); background: #fff; border-top: 1px solid var(--line); box-shadow: 0 -4px 18px rgba(20, 30, 50, .06); }
.bottom-action .primary { min-width: 200px; }
@media (max-width: 900px) { .detail-grid { grid-template-columns: 1fr; } .side { position: static; } }
@media (max-width: 720px) { .main { padding: 16px; } .info-row { grid-template-columns: 1fr; } .bottom-action { padding: 10px 12px; } .bottom-action .primary { min-width: 140px; flex: 1; } }
</style>
