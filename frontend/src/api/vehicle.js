import api from './auth'

export function registerVehicle(formData) {
  return api.post('/vehicles/register', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getMyVehicles() {
  return api.get('/vehicles/my')
}

export function getVehicleDetail(id) {
  return api.get(`/vehicles/detail/${id}`)
}

export function getAllVehicles() {
  return api.get('/vehicles/admin/all')
}

export function getPendingVehicles(params) {
  return api.get('/vehicles/admin/pending', { params })
}

export function getApprovedVehicles(params) {
  return api.get('/vehicles/admin/approved', { params })
}

export function exportApprovedVehicles(keyword) {
  return api.get('/vehicles/admin/approved/export', {
    params: keyword ? { keyword } : {},
    responseType: 'blob',
  })
}

export function auditVehicle(id, data) {
  return api.put(`/vehicles/admin/${id}/audit`, data)
}
