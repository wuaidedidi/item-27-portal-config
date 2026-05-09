import axios from 'axios'
import { ElMessage } from 'element-plus'

const recentMessages = new Set()

export const showError = (message) => {
  if (!message || recentMessages.has(message)) return
  recentMessages.add(message)
  window.setTimeout(() => recentMessages.delete(message), 2000)
  ElMessage.error({ message, grouping: true })
}

const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('portal_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res?.code !== 200) {
      showError(res?.message || '请求处理失败')
      const error = new Error(res?.message || '请求处理失败')
      error._isBusinessError = true
      return Promise.reject(error)
    }
    return res.data
  },
  (error) => {
    if (error._isBusinessError) return Promise.reject(error)
    const status = error.response?.status
    const backendMessage = error.response?.data?.message
    let message = backendMessage
    if (!message) {
      if (status === 401) message = '登录已过期，请重新登录'
      else if (status === 403) message = '当前账号暂无权限执行此操作'
      else if (status >= 500) message = '服务器错误，请稍后重试'
      else if (!error.response) message = '网络错误，请检查网络连接'
      else message = '请求处理失败'
    }
    showError(message)
    if (status === 401) {
      localStorage.removeItem('portal_token')
      if (window.location.pathname !== '/login') window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)

export default http
