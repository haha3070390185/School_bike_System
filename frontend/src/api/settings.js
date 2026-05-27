import api from './auth'

export function getSettings() {
  return api.get('/settings')
}

export function updateSettings(data) {
  return api.put('/settings', data)
}

export function getViolationTypes() {
  return api.get('/settings/violation-types')
}

export function updateViolationTypes(types) {
  return api.put('/settings/violation-types', { types })
}
