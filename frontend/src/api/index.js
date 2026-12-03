import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('xiaoshi_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => {
    const body = response.data
    if (body && typeof body === 'object' && Object.prototype.hasOwnProperty.call(body, 'code')) {
      if (body.code === 200) return body.data
      return Promise.reject(new Error(body.message || '请求失败'))
    }
    return body
  },
  (error) => {
    const status = error.response && error.response.status
    const message = (error.response && error.response.data && error.response.data.message) || error.message || '网络错误'
    if (status === 401) {
      localStorage.removeItem('xiaoshi_token')
      localStorage.removeItem('xiaoshi_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login?reason=expired'
      }
    }
    return Promise.reject(new Error(message))
  },
)

export default api
