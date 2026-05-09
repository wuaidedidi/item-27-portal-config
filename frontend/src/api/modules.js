import http from './http'

export const authApi = {
  login: (payload) => http.post('/auth/login', payload),
  register: (payload) => http.post('/auth/register', payload),
  me: () => http.get('/auth/me'),
  updateMe: (payload) => http.put('/auth/me', payload),
  updatePassword: (payload) => http.put('/auth/me/password', payload),
}

export const dashboardApi = {
  overview: () => http.get('/dashboard/overview'),
}

export const portalApi = {
  current: () => http.get('/portal/current'),
  updatePortal: (payload) => http.put('/portal/current', payload),
  list: (type) => http.get(`/portal/${type}`),
  create: (type, payload) => http.post(`/portal/${type}`, payload),
  update: (type, id, payload) => http.put(`/portal/${type}/${id}`, payload),
  remove: (type, id) => http.delete(`/portal/${type}/${id}`),
  publish: (payload) => http.post('/portal/publish', payload),
  rollback: (id, payload) => http.post(`/portal/rollback/${id}`, payload),
}

export const historyApi = {
  publish: () => http.get('/history/publish'),
  access: () => http.get('/history/access'),
  rollback: () => http.get('/history/rollback'),
}

export const statsApi = {
  track: (payload) => http.post('/stats/track', payload),
}

export const usersApi = {
  list: () => http.get('/users'),
  create: (payload) => http.post('/users', payload),
  update: (id, payload) => http.put(`/users/${id}`, payload),
}
