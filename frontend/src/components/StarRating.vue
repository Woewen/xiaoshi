<script setup>
defineProps({ modelValue: { type: Number, default: 5 } })
const emit = defineEmits(['update:modelValue'])
</script>

<template>
  <div class="stars">
    <button
      v-for="n in 5"
      :key="n"
      type="button"
      :aria-label="`${n} 星`"
      @click="emit('update:modelValue', n)"
    >
      <svg viewBox="0 0 24 24" :class="{ on: n <= modelValue }">
        <path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4 6.1 20.5l1.2-6.5L2.5 9.4l6.6-.9z" />
      </svg>
    </button>
    <span class="muted">{{ modelValue }} 星</span>
  </div>
</template>

<style scoped>
.stars { display: flex; align-items: center; gap: 4px; }
.stars button { border: none; background: transparent; padding: 0; line-height: 0; }
.stars svg { width: 24px; height: 24px; fill: #dfe2e8; }
.stars svg.on { fill: #f5a623; }
.stars span { margin-left: 8px; font-size: 13px; }
</style>
