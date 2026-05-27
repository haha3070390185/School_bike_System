import api from './auth'

export function createViolation(data) {
  return api.post('/violations', data)
}

export function getViolationsAdmin(params) {
  return api.get('/violations/admin/list', { params })
}

export function getMyViolations(params) {
  return api.get('/violations/my', { params })
}

export function deleteViolation(id) {
  return api.delete(`/violations/admin/${id}`)
}
