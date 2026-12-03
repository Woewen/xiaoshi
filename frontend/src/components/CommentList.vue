<script setup>
defineProps({
  comments: { type: Array, default: () => [] },
  currentUserId: { type: Number, default: 0 },
  publisherId: { type: Number, default: 0 },
})
const emit = defineEmits(['reply'])
</script>

<template>
  <div v-if="comments.length" class="comment-list">
    <div v-for="comment in comments" :key="comment.id" class="comment">
      <span class="avatar">{{ (comment.user?.nickname || '用').charAt(0) }}</span>
      <div class="body">
        <div class="line">
          <strong>{{ comment.user?.nickname || '用户' }}</strong>
          <span v-if="comment.user_id === publisherId" class="tag">发布者</span>
          <span class="muted">{{ comment.created_at }}</span>
          <button
            v-if="currentUserId && currentUserId === publisherId && comment.user_id !== currentUserId"
            class="reply-btn"
            @click="emit('reply', comment)"
          >回复</button>
        </div>
        <p>{{ comment.content }}</p>
      </div>
    </div>
  </div>
  <div v-else class="empty small">还没有留言，来问点什么吧</div>
</template>

<style scoped>
.comment-list { display: flex; flex-direction: column; gap: 14px; }
.comment { display: flex; gap: 10px; }
.avatar { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: var(--brand-soft); color: var(--brand-dark); font-weight: 700; flex-shrink: 0; }
.body { flex: 1; }
.line { display: flex; align-items: center; gap: 8px; font-size: 13px; }
.line .muted { font-size: 12px; }
.reply-btn { margin-left: auto; border: none; background: transparent; color: var(--brand); font-size: 12px; }
.comment p { margin: 4px 0 0; white-space: pre-wrap; word-break: break-word; }
.empty.small { padding: 20px; text-align: center; color: var(--muted); font-size: 13px; }
</style>
