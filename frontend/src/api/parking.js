import api from './auth'

export function getParkingZones() {
  return api.get('/parking/list')
}

export function createParkingZone(data) {
  return api.post('/parking', data)
}

export function updateParkingZone(id, data) {
  return api.put(`/parking/${id}`, data)
}

export function deleteParkingZone(id) {
  return api.delete(`/parking/${id}`)
}
