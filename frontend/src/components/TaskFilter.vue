<script setup>
import { ref, watch } from 'vue'

const props = defineProps({ filters: { type: Object, required: true } })
const emit = defineEmits(['change'])

const categories = ['代取快递', '跑腿代买', '学习互助', '生活帮忙', '其他']
const local = ref({ ...props.filters })

watch(() => props.filters, (value) => { local.value = { ...value } }, { deep: true })

function patch(key, value) {
  emit('change', { [key]: value })
}
</script>

<template>
  <div class="filter card">
    <div class="category-row">
      <button
        v-for="item in categories"
        :key="item"
        class="cat-btn"
        :class="{ active: local.category === item }"
        @click="patch('category', local.category === item ? '' : item)"
      >{{ item }}</button>
    </div>
    <div class="control-row">
      <input
        v-model="local.keyword"
        class="search"
        placeholder="搜索标题或描述，例如：快递"
        @keyup.enter="patch('keyword', local.keyword)"
      />
      <button class="btn primary" @click="patch('keyword', local.keyword)">搜索</button>
      <select :value="local.status" @change="patch('status', $event.target.value)">
        <option value="">全部状态</option>
        <option value="pending">待接单</option>
        <option value="accepted">进行中</option>
        <option value="confirming">待确认</option>
        <option value="completed">已完成</option>
      </select>
      <select :value="local.sort" @change="patch('sort', $event.target.value)">
        <option value="latest">最新发布</option>
        <option value="reward_desc">悬赏金最高</option>
        <option value="deadline_asc">截止最近</option>
      </select>
    </div>
  </div>
</template>

<style scoped>
.filter { padding: 14px 16px; margin-bottom: 18px; }
.category-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.cat-btn { padding: 6px 13px; border: 1px solid var(--line); border-radius: 999px; background: #fff; color: #555c6b; font-size: 13px; }
.cat-btn:hover, .cat-btn.active { background: var(--brand-soft); color: var(--brand-dark); border-color: #ffc9ae; font-weight: 600; }
.control-row { display: flex; gap: 8px; flex-wrap: wrap; }
.search { flex: 1; min-width: 180px; padding: 9px 12px; border: 1px solid var(--line); border-radius: 9px; outline: none; }
.search:focus { border-color: var(--brand); }
.control-row select { padding: 9px 10px; border: 1px solid var(--line); border-radius: 9px; background: #fff; }
</style>
