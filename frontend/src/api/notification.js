import api from './auth'

export function createNotification(data) {
  return api.post('/notifications', data)
}

export function getNotificationsAdmin(params) {
  return api.get('/notifications/admin/list', { params })
}

export function deleteNotification(id) {
  return api.delete(`/notifications/admin/${id}`)
}

export function getNotificationsUser(params) {
  return api.get('/notifications/list', { params })
}

export function getUnreadCount() {
  return api.get('/notifications/unread-count')
}

export function markAsRead(id) {
  return api.post(`/notifications/${id}/read`)
}
