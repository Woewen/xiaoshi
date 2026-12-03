<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'
import { money } from '../utils/format'

const wallet = ref({ balance: 0, frozen: 0 })
const transactions = ref([])
const type = ref('')
const amount = ref('')
const error = ref('')
const message = ref('')
const busy = ref(false)
const types = [
  { value: '', text: '全部' },
  { value: 'recharge', text: '充值' },
  { value: 'freeze', text: '冻结' },
  { value: 'unfreeze', text: '解冻' },
  { value: 'income', text: '收入' },
  { value: 'expense', text: '支出' },
]

async function load() {
  try {
    const [data, list] = await Promise.all([
      api.get('/wallet'),
      api.get('/wallet/transactions', { params: type.value ? { type: type.value } : {} }),
    ])
    wallet.value = data
    transactions.value = list.list
  } catch (e) {
    error.value = e.message
  }
}

async function submit(action) {
  error.value = ''
  message.value = ''
  const value = Number(amount.value)
  if (!value || value <= 0) { error.value = '请输入大于 0 的金额'; return }
  busy.value = true
  try {
    const result = await api.post(`/wallet/${action}`, { amount: value })
    wallet.value.balance = result.balance
    message.value = action === 'recharge' ? '模拟充值成功' : '提现记录已生成'
    amount.value = ''
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="container">
    <div class="page-head"><h1>我的钱包</h1><p>平台担保的虚拟钱包：发布时冻结，确认完成后划转。</p></div>
    <div v-if="error" class="alert error">{{ error }}</div>
    <div v-if="message" class="alert success">{{ message }}</div>

    <section class="card balance-card">
      <div class="left">
        <div class="label">可用余额（模拟币）</div>
        <div class="big">{{ money(wallet.balance) }}</div>
        <div class="frozen">冻结金额：<strong>{{ money(wallet.frozen) }}</strong> <span class="muted">（发布任务时冻结，确认或取消后解除）</span></div>
        <div class="status">账户状态：<span class="ok">正常</span></div>
      </div>
      <div class="right">
        <div class="field">
          <label>金额（元）</label>
          <input v-model="amount" type="number" min="0.01" step="0.01" placeholder="例如：50" />
        </div>
        <div class="btn-row">
          <button class="btn primary" :disabled="busy" @click="submit('recharge')">模拟充值</button>
          <button class="btn" :disabled="busy" @click="submit('withdraw')">提现</button>
        </div>
        <p class="hint demo">充值和提现均为演示操作，只改平台内的虚拟余额，不产生真实扣款和转账。</p>
      </div>
    </section>

    <section class="card history-card">
      <div class="history-head">
        <h2 class="section-title">收支明细 <small>每一笔都有记录</small></h2>
        <select v-model="type" @change="load">
          <option v-for="item in types" :key="item.value" :value="item.value">{{ item.text }}</option>
        </select>
      </div>
      <div v-if="transactions.length" class="transactions">
        <div v-for="item in transactions" :key="item.id" class="transaction">
          <span class="tx-type" :class="'tx-' + item.type">{{ item.type_text }}</span>
          <div class="tx-body">
            <strong>{{ item.remark }}</strong>
            <span class="muted">{{ item.created_at }}</span>
          </div>
          <span class="tx-amount" :class="{ plus: item.amount > 0, minus: item.amount < 0 }">
            {{ item.amount > 0 ? '+' : '' }}{{ money(item.amount) }}
          </span>
        </div>
      </div>
      <div v-else class="empty">暂无流水记录</div>
    </section>
  </div>
</template>

<style scoped>
.balance-card { display: grid; grid-template-columns: 1fr 320px; gap: 30px; padding: 28px; margin-bottom: 18px; }
.label { color: var(--muted); font-size: 13px; }
.big { font-size: 46px; font-weight: 800; color: var(--brand); line-height: 1.3; }
.frozen { font-size: 13px; }
.status { margin-top: 10px; font-size: 13px; }
.ok { color: var(--completed); font-weight: 700; }
.right { padding-left: 28px; border-left: 1px solid var(--line); }
.btn-row { display: flex; gap: 10px; }
.demo { margin: 12px 0 0; line-height: 1.6; }
.history-card { padding: 20px; }
.history-head { display: flex; align-items: center; justify-content: space-between; }
.history-head select { padding: 8px 10px; border: 1px solid var(--line); border-radius: 8px; }
.transaction { display: flex; align-items: center; gap: 14px; padding: 13px 0; border-bottom: 1px dashed var(--line); }
.transaction:last-child { border-bottom: none; }
.tx-type { display: grid; place-items: center; width: 42px; height: 42px; border-radius: 12px; background: #f2f3f6; color: var(--muted); font-size: 12px; flex-shrink: 0; }
.tx-recharge, .tx-income { background: #e6f6ee; color: var(--completed); }
.tx-expense { background: #fff0e8; color: var(--brand-dark); }
.tx-freeze, .tx-unfreeze { background: #e8f2fd; color: var(--accepted); }
.tx-body { display: flex; flex-direction: column; flex: 1; font-size: 13px; }
.tx-amount { font-weight: 700; font-size: 15px; }
.tx-amount.plus { color: var(--completed); }
.tx-amount.minus { color: var(--brand); }
@media (max-width: 860px) { .balance-card { grid-template-columns: 1fr; } .right { padding-left: 0; border-left: none; } }
</style>
