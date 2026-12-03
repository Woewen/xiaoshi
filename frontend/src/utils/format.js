export function money(value) {
  const number = Number(value || 0)
  return '¥' + number.toFixed(2)
}

export function statusClass(status) {
  return 'status-' + (status || 'pending')
}
