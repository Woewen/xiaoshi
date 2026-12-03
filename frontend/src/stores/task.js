import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api'

export const useTaskStore = defineStore('task', () => {
  const list = ref([])
  const total = ref(0)
  const loading = ref(false)
  const filters = ref({
    category: '',
    status: '',
    keyword: '',
    sort: 'latest',
    page: 1,
    size: 10,
  })

  async function load() {
    loading.value = true
    try {
      const params = { ...filters.value }
      Object.keys(params).forEach((key) => {
        if (params[key] === '' || params[key] === null) delete params[key]
      })
      const data = await api.get('/tasks', { params })
      list.value = data.list
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  function setFilter(patch) {
    filters.value = { ...filters.value, ...patch, page: 1 }
  }

  return { list, total, loading, filters, load, setFilter }
})
