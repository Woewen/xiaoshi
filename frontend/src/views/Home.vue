<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import api from '../api'
import { useTaskStore } from '../stores/task'
import { money } from '../utils/format'
import TaskCard from '../components/TaskCard.vue'
import TaskFilter from '../components/TaskFilter.vue'

const taskStore = useTaskStore()
const latest = ref([])
const active = ref(0)
const notice = { key: 'notice', type: 'notice', title: '平台公告', description: '校拾上线啦！发布悬赏先冻结赏金，确认完成后自动划转，互助更安心。' }
const slides = ref([notice])
let timer = null

const categories = [
  { name: '代取快递', color: '#e76f3a', desc: '顺路取件，省时省力' },
  { name: '跑腿代买', color: '#3b82c4', desc: '食堂超市，帮忙代买' },
  { name: '学习互助', color: '#7b5cd6', desc: '答疑补课，共同进步' },
  { name: '生活帮忙', color: '#2e9e6b', desc: '搬东西、占座、借物' },
  { name: '其他', color: '#8891a0', desc: '更多校园小忙' },
]

const noticeSlides = computed(() => slides.value)

function goCategory(name) {
  taskStore.setFilter({ category: name })
  taskStore.load()
  document.getElementById('task-list')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function changeFilter(patch) {
  taskStore.setFilter(patch)
  taskStore.load()
}

function nextPage() {
  if (taskStore.filters.page * taskStore.filters.size < taskStore.total) {
    taskStore.filters.page += 1
    taskStore.load()
  }
}

function prevPage() {
  if (taskStore.filters.page > 1) {
    taskStore.filters.page -= 1
    taskStore.load()
  }
}

function move(delta) {
  active.value = (active.value + delta + slides.value.length) % slides.value.length
}

onMounted(async () => {
  taskStore.load()
  try {
    const hot = await api.get('/tasks', { params: { status: 'pending', sort: 'reward_desc', page: 1, size: 2 } })
    slides.value = [notice, ...hot.list.map((task) => ({ key: `task-${task.id}`, type: 'task', ...task }))]
    const done = await api.get('/tasks', { params: { status: 'completed', sort: 'latest', page: 1, size: 6 } })
    latest.value = done.list
  } catch (error) {
    // 首页轮播和动态区是增强信息，失败不影响主列表
  }
  timer = window.setInterval(() => {
    if (slides.value.length > 1) active.value = (active.value + 1) % slides.value.length
  }, 4500)
})

onUnmounted(() => { if (timer) window.clearInterval(timer) })
</script>

<template>
  <div class="container">
    <section class="hero card">
      <div
        v-for="(slide, index) in noticeSlides"
        :key="slide.key"
        class="slide"
        :class="[{ active: index === active }, slide.type]"
      >
        <div class="slide-content">
          <span class="slide-label">{{ slide.type === 'notice' ? '公告' : '热门任务' }}</span>
          <h2>{{ slide.title }}</h2>
          <p>{{ slide.description }}</p>
          <div v-if="slide.type === 'task'" class="slide-foot">
            <strong>{{ money(slide.reward) }}</strong>
            <RouterLink :to="`/tasks/${slide.id}`" class="slide-link">去看看 →</RouterLink>
          </div>
        </div>
      </div>
      <button class="arrow left" aria-label="上一张" @click="move(-1)">‹</button>
      <button class="arrow right" aria-label="下一张" @click="move(1)">›</button>
      <div class="dots">
        <button
          v-for="(slide, index) in noticeSlides"
          :key="slide.key"
          :class="{ active: index === active }"
          :aria-label="`第 ${index + 1} 张`"
          @click="active = index"
        ></button>
      </div>
    </section>

    <section class="entries">
      <h2 class="section-title">功能入口 <small>按分类找任务</small></h2>
      <div class="entry-grid">
        <button v-for="item in categories" :key="item.name" class="entry card" @click="goCategory(item.name)">
          <span class="entry-icon" :style="{ background: item.color }">{{ item.name.charAt(0) }}</span>
          <span class="entry-text"><strong>{{ item.name }}</strong><small>{{ item.desc }}</small></span>
        </button>
      </div>
    </section>

    <section id="task-list" class="task-section">
      <h2 class="section-title">悬赏任务 <small>共 {{ taskStore.total }} 条</small></h2>
      <TaskFilter :filters="taskStore.filters" @change="changeFilter" />
      <div v-if="taskStore.loading" class="loading card">正在加载任务…</div>
      <div v-else-if="taskStore.list.length" class="task-grid">
        <TaskCard v-for="task in taskStore.list" :key="task.id" :task="task" />
      </div>
      <div v-else class="empty card">暂无任务，换个筛选条件试试，或者 <RouterLink to="/tasks/new" class="link">发布第一条悬赏</RouterLink></div>
      <div class="pager" v-if="taskStore.total > taskStore.filters.size">
        <button class="btn" :disabled="taskStore.filters.page <= 1" @click="prevPage">上一页</button>
        <span>第 {{ taskStore.filters.page }} / {{ Math.ceil(taskStore.total / taskStore.filters.size) }} 页</span>
        <button class="btn" :disabled="taskStore.filters.page * taskStore.filters.size >= taskStore.total" @click="nextPage">下一页</button>
      </div>
    </section>

    <section class="latest">
      <h2 class="section-title">最新动态 <small>刚刚完成的任务</small></h2>
      <div v-if="latest.length" class="latest-list card">
        <RouterLink v-for="task in latest" :key="task.id" :to="`/tasks/${task.id}`" class="latest-item">
          <span class="dot"></span>
          <span class="latest-title">{{ task.title }}</span>
          <span class="muted">{{ task.accepter?.nickname }} 已完成 · {{ task.updated_at }}</span>
          <strong>{{ money(task.reward) }}</strong>
        </RouterLink>
      </div>
      <div v-else class="empty card">还没有刚完成的任务，等你来促成第一单</div>
    </section>
  </div>
</template>

<style scoped>
.hero { position: relative; height: 220px; overflow: hidden; margin-bottom: 28px; }
.slide { position: absolute; inset: 0; opacity: 0; transition: opacity .5s ease; display: flex; align-items: center; padding: 0 48px; }
.slide.active { opacity: 1; }
.slide.notice { background: linear-gradient(120deg, #e76f3a, #f2a65a); color: #fff; }
.slide.task { background: linear-gradient(120deg, #35415c, #5b6b8c); color: #fff; }
.slide-label { display: inline-block; padding: 2px 10px; border: 1px solid rgba(255,255,255,.6); border-radius: 999px; font-size: 12px; margin-bottom: 10px; }
.slide h2 { margin: 0 0 6px; font-size: 28px; }
.slide p { margin: 0; max-width: 620px; opacity: .92; }
.slide-foot { display: flex; align-items: center; gap: 18px; margin-top: 14px; }
.slide-foot strong { font-size: 22px; }
.slide-link { padding: 6px 14px; background: rgba(255,255,255,.18); border-radius: 8px; font-size: 13px; }
.arrow { position: absolute; top: 50%; transform: translateY(-50%); width: 34px; height: 34px; border: none; border-radius: 50%; background: rgba(255,255,255,.25); color: #fff; font-size: 22px; line-height: 1; }
.arrow:hover { background: rgba(255,255,255,.4); }
.arrow.left { left: 12px; } .arrow.right { right: 12px; }
.dots { position: absolute; bottom: 14px; left: 0; right: 0; display: flex; justify-content: center; gap: 6px; }
.dots button { width: 7px; height: 7px; border: none; border-radius: 99px; background: rgba(255,255,255,.5); padding: 0; }
.dots button.active { width: 20px; background: #fff; }

.entries { margin-bottom: 28px; }
.entry-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }
.entry { display: flex; align-items: center; gap: 10px; padding: 16px 12px; text-align: left; border: 1px solid var(--line); }
.entry:hover { border-color: #ffc9ae; transform: translateY(-2px); }
.entry-icon { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 10px; color: #fff; font-weight: 700; flex-shrink: 0; }
.entry-text { display: flex; flex-direction: column; line-height: 1.35; }
.entry-text strong { font-size: 14px; }
.entry-text small { font-size: 11px; color: var(--muted); }

.task-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px; }
.pager { display: flex; justify-content: center; align-items: center; gap: 14px; margin-top: 20px; color: var(--muted); }
.link { color: var(--brand); font-weight: 600; }

.latest { margin-top: 32px; }
.latest-list { padding: 4px 18px; }
.latest-item { display: flex; align-items: center; gap: 12px; padding: 12px 0; border-bottom: 1px dashed var(--line); font-size: 13px; }
.latest-item:last-child { border-bottom: none; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--completed); flex-shrink: 0; }
.latest-title { font-weight: 600; flex: 1; }
.latest-item strong { color: var(--brand); }

@media (max-width: 860px) { .entry-grid { grid-template-columns: repeat(2, 1fr); } .task-grid { grid-template-columns: 1fr; } }
@media (max-width: 720px) {
  .hero { height: 190px; }
  .slide { padding: 0 40px; }
  .slide h2 { font-size: 21px; }
  .slide p { font-size: 13px; }
  .latest-item { flex-wrap: wrap; }
}
</style>
