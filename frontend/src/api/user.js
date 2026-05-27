import api from './auth'

export function getUsers(params) {
  return api.get('/auth/admin/users', { params })
}

export function createUser(data) {
  return api.post('/auth/register', data)
}

export function updateUser(userId, data) {
  return api.put(`/auth/admin/users/${userId}`, data)
}

export function deleteUser(userId) {
  return api.delete(`/auth/admin/users/${userId}`)
}

export function importUsers(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/auth/admin/users/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
