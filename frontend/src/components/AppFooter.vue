<template>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>校拾</strong>
        <span class="sep">·</span>
        <span>校园悬赏互助平台</span>
      </div>
      <div class="muted">虚拟钱包演示项目，不涉及真实支付与转账</div>
    </div>
  </footer>
</template>

<style scoped>
.site-footer { border-top: 1px solid var(--line); background: #fff; padding: 20px 0; color: var(--muted); font-size: 12px; }
.footer-inner { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.sep { margin: 0 6px; }
@media (max-width: 720px) { .footer-inner { justify-content: center; text-align: center; } }
</style>
