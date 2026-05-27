import api from './auth'

export function getOverviewStats() {
  return api.get('/stats/overview')
}
