<template>
  <div class="container narrow">
    <div class="page-head"><h1>消息通知</h1><p>个人中心功能菜单</p></div>
    <div class="card notice">
      <span class="mark">息</span>
      <h2>消息通知是内测版功能</h2>
      <p>当前版本暂不提供站内通知。任务状态（待接单、进行中、待确认、已完成）请刷新页面后在任务详情或个人中心查看。</p>
      <RouterLink class="btn primary" to="/me">返回个人中心</RouterLink>
    </div>
  </div>
</template>

<style scoped>
.narrow { max-width: 640px; }
.notice { padding: 32px; text-align: center; }
.mark { display: inline-grid; place-items: center; width: 54px; height: 54px; border-radius: 15px; background: var(--brand-soft); color: var(--brand-dark); font-size: 22px; font-weight: 700; }
h2 { margin: 16px 0 8px; }
p { color: var(--muted); margin-bottom: 20px; }
</style>
