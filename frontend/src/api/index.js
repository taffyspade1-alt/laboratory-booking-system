import request from './request'

export const authApi = {
  login: (data) => request.post('/auth/login', data),
  register: (data) => request.post('/auth/register', data),
  me: () => request.get('/auth/me')
}

export const labApi = {
  list: (params) => request.get('/labs', { params }),
  detail: (id) => request.get(`/labs/${id}`),
  create: (data) => request.post('/labs', data),
  update: (id, data) => request.put(`/labs/${id}`, data),
  remove: (id) => request.delete(`/labs/${id}`)
}

export const equipmentApi = {
  list: (params) => request.get('/equipment', { params }),
  create: (data) => request.post('/equipment', data),
  update: (id, data) => request.put(`/equipment/${id}`, data),
  remove: (id) => request.delete(`/equipment/${id}`)
}

export const reservationApi = {
  create: (data) => request.post('/reservations', data),
  mine: (params) => request.get('/reservations/mine', { params }),
  cancel: (id) => request.post(`/reservations/${id}/cancel`),
  list: (params) => request.get('/reservations', { params }),
  review: (id, data) => request.post(`/reservations/${id}/review`, data),
  complete: (id) => request.post(`/reservations/${id}/complete`),
  adminCancel: (id) => request.post(`/reservations/${id}/admin-cancel`)
}

export const userApi = {
  list: (params) => request.get('/users', { params }),
  create: (data) => request.post('/users', data),
  update: (id, data) => request.put(`/users/${id}`, data),
  remove: (id) => request.delete(`/users/${id}`)
}
