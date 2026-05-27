<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <button @click="$router.push('/admin')" class="text-gray-400 hover:text-gray-600">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
              </svg>
            </button>
            <span class="text-lg font-bold text-gray-800">数据统计</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div v-if="loading" class="text-center py-20 text-gray-400">加载中...</div>
      <div v-else>
        <!-- Overview cards -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <div class="bg-white rounded-xl border border-gray-100 p-5">
            <p class="text-sm text-gray-500">注册用户</p>
            <p class="text-3xl font-bold text-gray-800 mt-1">{{ stats.users.total }}</p>
            <p class="text-xs text-green-600 mt-2">+{{ stats.users.new_this_week }} 本周新增</p>
          </div>
          <div class="bg-white rounded-xl border border-gray-100 p-5">
            <p class="text-sm text-gray-500">已通过车辆</p>
            <p class="text-3xl font-bold text-green-600 mt-1">{{ stats.vehicles.approved }}</p>
            <p class="text-xs text-gray-400 mt-2">共 {{ stats.vehicles.total }} 辆登记</p>
          </div>
          <div class="bg-white rounded-xl border border-gray-100 p-5">
            <p class="text-sm text-gray-500">待审核</p>
            <p class="text-3xl font-bold text-amber-600 mt-1">{{ stats.vehicles.pending }}</p>
            <p class="text-xs text-gray-400 mt-2">已驳回 {{ stats.vehicles.rejected }}</p>
          </div>
          <div class="bg-white rounded-xl border border-gray-100 p-5">
            <p class="text-sm text-gray-500">本月违规</p>
            <p class="text-3xl font-bold text-red-600 mt-1">{{ stats.violations.this_month }}</p>
            <p class="text-xs text-gray-400 mt-2">总计 {{ stats.violations.total }} 条</p>
          </div>
        </div>

        <!-- Charts row 1 -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <!-- Vehicle status distribution -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">车辆状态分布</h3>
            <div class="space-y-3">
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">已通过</span>
                <div class="flex items-center gap-2">
                  <div class="w-32 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-green-500 rounded-full" :style="{ width: percent(stats.vehicles.approved, stats.vehicles.total) }"></div>
                  </div>
                  <span class="text-sm font-medium text-gray-700 w-8 text-right">{{ stats.vehicles.approved }}</span>
                </div>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">待审核</span>
                <div class="flex items-center gap-2">
                  <div class="w-32 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-amber-500 rounded-full" :style="{ width: percent(stats.vehicles.pending, stats.vehicles.total) }"></div>
                  </div>
                  <span class="text-sm font-medium text-gray-700 w-8 text-right">{{ stats.vehicles.pending }}</span>
                </div>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">已驳回</span>
                <div class="flex items-center gap-2">
                  <div class="w-32 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-red-500 rounded-full" :style="{ width: percent(stats.vehicles.rejected, stats.vehicles.total) }"></div>
                  </div>
                  <span class="text-sm font-medium text-gray-700 w-8 text-right">{{ stats.vehicles.rejected }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Battery type -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">电池类型分布</h3>
            <div class="flex items-center justify-center gap-8 py-4">
              <div class="text-center">
                <div class="w-20 h-20 rounded-full border-4 border-red-400 flex items-center justify-center mb-2">
                  <span class="text-lg font-bold text-red-600">{{ stats.vehicles.lithium }}</span>
                </div>
                <p class="text-sm text-gray-600">锂电池</p>
                <p class="text-xs text-gray-400">{{ percent(stats.vehicles.lithium, stats.vehicles.total) }}</p>
              </div>
              <div class="text-center">
                <div class="w-20 h-20 rounded-full border-4 border-green-400 flex items-center justify-center mb-2">
                  <span class="text-lg font-bold text-green-600">{{ stats.vehicles.non_lithium }}</span>
                </div>
                <p class="text-sm text-gray-600">非锂电池</p>
                <p class="text-xs text-gray-400">{{ percent(stats.vehicles.non_lithium, stats.vehicles.total) }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Charts row 2 -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <!-- Vehicle types -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">车辆类型统计</h3>
            <div v-if="stats.vehicles.types.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无数据</div>
            <div v-else class="space-y-2">
              <div v-for="t in stats.vehicles.types" :key="t.name" class="flex items-center justify-between">
                <span class="text-sm text-gray-600">{{ t.name }}</span>
                <div class="flex items-center gap-2">
                  <div class="w-24 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-indigo-500 rounded-full" :style="{ width: percent(t.count, stats.vehicles.total) }"></div>
                  </div>
                  <span class="text-sm font-medium text-gray-700 w-8 text-right">{{ t.count }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Violation types -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">违规类型统计</h3>
            <div v-if="stats.violations.types.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无数据</div>
            <div v-else class="space-y-2">
              <div v-for="t in stats.violations.types" :key="t.name" class="flex items-center justify-between">
                <span class="text-sm text-gray-600">{{ t.name }}</span>
                <div class="flex items-center gap-2">
                  <div class="w-24 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div class="h-full bg-red-400 rounded-full" :style="{ width: percent(t.count, stats.violations.total) }"></div>
                  </div>
                  <span class="text-sm font-medium text-gray-700 w-8 text-right">{{ t.count }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Charts row 3: Trends -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <!-- Monthly registrations trend -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">近6月车辆登记趋势</h3>
            <div class="flex items-end justify-between gap-2 h-40 px-2">
              <div v-for="m in stats.vehicles.monthly_registrations" :key="m.month" class="flex-1 flex flex-col items-center gap-1">
                <span class="text-xs font-medium text-gray-700">{{ m.count }}</span>
                <div class="w-full bg-indigo-400 rounded-t" :style="{ height: barHeight(m.count, maxRegistration) }"></div>
                <span class="text-xs text-gray-400">{{ m.month.slice(5) }}月</span>
              </div>
            </div>
          </div>

          <!-- Monthly violations trend -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h3 class="text-base font-semibold text-gray-800 mb-4">近6月违规趋势</h3>
            <div class="flex items-end justify-between gap-2 h-40 px-2">
              <div v-for="m in stats.violations.monthly_trend" :key="m.month" class="flex-1 flex flex-col items-center gap-1">
                <span class="text-xs font-medium text-gray-700">{{ m.count }}</span>
                <div class="w-full bg-red-400 rounded-t" :style="{ height: barHeight(m.count, maxViolation) }"></div>
                <span class="text-xs text-gray-400">{{ m.month.slice(5) }}月</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Severity -->
        <div class="mt-6 bg-white rounded-xl border border-gray-100 p-6">
          <h3 class="text-base font-semibold text-gray-800 mb-4">违规严重程度分布</h3>
          <div v-if="stats.violations.severity.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无数据</div>
          <div v-else class="flex items-center gap-6">
            <div v-for="s in stats.violations.severity" :key="s.name" class="flex items-center gap-2">
              <span :class="s.name === '严重' ? 'bg-red-500' : 'bg-amber-500'" class="w-3 h-3 rounded-full"></span>
              <span class="text-sm text-gray-700">{{ s.name }}：{{ s.count }} 次</span>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getOverviewStats } from '../api/stats'

const loading = ref(true)
const stats = ref({
  users: { total: 0, new_this_week: 0 },
  vehicles: { total: 0, approved: 0, pending: 0, rejected: 0, types: [], lithium: 0, non_lithium: 0, monthly_registrations: [] },
  violations: { total: 0, this_month: 0, types: [], severity: [], monthly_trend: [] },
})

const maxRegistration = computed(() => Math.max(...stats.value.vehicles.monthly_registrations.map(m => m.count), 1))
const maxViolation = computed(() => Math.max(...stats.value.violations.monthly_trend.map(m => m.count), 1))

function percent(value, total) {
  if (!total) return '0%'
  return Math.round((value / total) * 100) + '%'
}

function barHeight(value, max) {
  if (!max) return '4px'
  return Math.max(4, (value / max) * 120) + 'px'
}

async function loadStats() {
  try {
    const res = await getOverviewStats()
    stats.value = res.data
  } catch (e) {
    console.error('加载统计数据失败', e)
  } finally {
    loading.value = false
  }
}

onMounted(loadStats)
</script>
