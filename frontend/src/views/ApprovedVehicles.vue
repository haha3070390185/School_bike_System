<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <button @click="$router.push('/admin')" class="flex items-center gap-2 text-gray-500 hover:text-indigo-600 transition-colors">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
              </svg>
              <span class="text-sm">返回</span>
            </button>
            <div class="w-px h-6 bg-gray-200"></div>
            <span class="text-lg font-bold text-gray-800">已通过车辆</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Search bar -->
      <div class="bg-white rounded-xl border border-gray-100 p-5 mb-6">
        <div class="flex flex-wrap items-end gap-4">
          <div class="flex-1 min-w-[240px]">
            <label class="block text-sm text-gray-600 mb-1">搜索</label>
            <input
              v-model="keyword"
              type="text"
              placeholder="输入车牌号或学号/工号"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              @keyup.enter="handleSearch"
            />
          </div>
          <div class="flex gap-2">
            <button
              @click="handleSearch"
              class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
            >
              搜索
            </button>
            <button
              @click="handleReset"
              class="px-4 py-2 bg-gray-100 text-gray-600 text-sm rounded-lg hover:bg-gray-200 transition-colors"
            >
              重置
            </button>
            <button
              @click="handleExport"
              :disabled="exporting"
              class="flex items-center gap-1.5 px-4 py-2 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
              </svg>
              <span>{{ exporting ? '导出中...' : '导出CSV' }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Table -->
      <div class="bg-white rounded-xl border border-gray-100 overflow-hidden">
        <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
          <h2 class="text-base font-semibold text-gray-800">已通过车辆列表</h2>
          <span class="text-xs bg-green-100 text-green-700 px-2.5 py-1 rounded-full font-medium">共 {{ total }} 辆</span>
        </div>

        <div v-if="loading" class="flex items-center justify-center py-20">
          <div class="w-8 h-8 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></div>
        </div>

        <div v-else-if="vehicles.length === 0" class="flex flex-col items-center justify-center py-20 text-gray-400">
          <svg class="w-16 h-16 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
          </svg>
          <p>暂无已通过车辆</p>
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="text-left py-3 px-4 text-gray-500 font-medium">学号/工号</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">车牌号</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">车辆类型</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">电池类型</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">锂电池</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">登记时间</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="v in vehicles" :key="v.id" class="border-b border-gray-50 hover:bg-gray-50/50 transition-colors">
                <td class="py-3 px-4 text-gray-700 font-medium">{{ v.owner_id }}</td>
                <td class="py-3 px-4 text-gray-700">{{ v.plate_number }}</td>
                <td class="py-3 px-4">
                  <span class="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs">{{ v.vehicle_type }}</span>
                </td>
                <td class="py-3 px-4 text-gray-500">{{ v.battery_type }}</td>
                <td class="py-3 px-4">
                  <span v-if="v.is_lithium" class="text-red-600 text-xs font-medium">是</span>
                  <span v-else class="text-gray-400 text-xs">否</span>
                </td>
                <td class="py-3 px-4 text-gray-500">{{ formatDate(v.created_at) }}</td>
                <td class="py-3 px-4">
                  <span class="px-2 py-0.5 bg-green-50 text-green-700 rounded text-xs font-medium">已通过</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="px-6 py-4 border-t border-gray-100 flex items-center justify-between">
          <p class="text-sm text-gray-500">
            第 {{ page }} / {{ totalPages }} 页，共 {{ total }} 条
          </p>
          <div class="flex items-center gap-2">
            <button
              @click="goPage(page - 1)"
              :disabled="page <= 1"
              class="px-3 py-1.5 text-sm border border-gray-200 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              上一页
            </button>
            <button
              @click="goPage(page + 1)"
              :disabled="page >= totalPages"
              class="px-3 py-1.5 text-sm border border-gray-200 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              下一页
            </button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getApprovedVehicles, exportApprovedVehicles } from '../api/vehicle'

const vehicles = ref([])
const loading = ref(false)
const exporting = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const totalPages = ref(0)
const keyword = ref('')

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' })
}

async function fetchList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value.trim()) params.keyword = keyword.value.trim()

    const res = await getApprovedVehicles(params)
    vehicles.value = res.data.vehicles
    total.value = res.data.total
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error('加载已通过车辆列表失败', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchList()
}

function handleReset() {
  keyword.value = ''
  page.value = 1
  fetchList()
}

function goPage(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  fetchList()
}

async function handleExport() {
  exporting.value = true
  try {
    const res = await exportApprovedVehicles(keyword.value.trim() || null)
    const blob = new Blob([res.data], { type: 'text/csv;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'approved_vehicles.csv'
    link.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    alert('导出失败：' + (e.response?.data?.detail || '未知错误'))
  } finally {
    exporting.value = false
  }
}

onMounted(fetchList)
</script>
