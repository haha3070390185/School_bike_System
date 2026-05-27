<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <button @click="$router.push('/dashboard')" class="text-gray-400 hover:text-gray-600">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
              </svg>
            </button>
            <span class="text-lg font-bold text-gray-800">我的违规记录</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div v-if="violations.length === 0" class="text-center py-20">
        <div class="w-16 h-16 bg-green-50 rounded-2xl flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
        </div>
        <p class="text-gray-500">暂无违规记录，请继续保持！</p>
      </div>
      <div v-else class="space-y-3">
        <div v-for="v in violations" :key="v.id"
          class="bg-white rounded-xl border border-gray-100 p-5">
          <div class="flex items-start justify-between">
            <div>
              <div class="flex items-center gap-2">
                <h3 class="font-medium text-gray-800">{{ v.violation_type }}</h3>
                <span :class="v.severity === '严重' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700'"
                  class="px-2 py-0.5 rounded text-xs font-medium">{{ v.severity }}</span>
              </div>
              <p class="text-sm text-gray-500 mt-1">地点：{{ v.location }}</p>
              <p v-if="v.description" class="text-sm text-gray-500 mt-1">{{ v.description }}</p>
              <p class="text-xs text-gray-400 mt-2">车牌：{{ v.plate_number }} · {{ formatDate(v.created_at) }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="totalPages > 1" class="flex items-center justify-center gap-2 mt-6">
        <button @click="goPage(page - 1)" :disabled="page <= 1" class="px-3 py-1 rounded border text-sm disabled:opacity-50">上一页</button>
        <span class="text-sm text-gray-600">{{ page }} / {{ totalPages }}</span>
        <button @click="goPage(page + 1)" :disabled="page >= totalPages" class="px-3 py-1 rounded border text-sm disabled:opacity-50">下一页</button>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getMyViolations } from '../api/violation'

const violations = ref([])
const page = ref(1)
const totalPages = ref(1)

async function loadViolations() {
  try {
    const res = await getMyViolations({ page: page.value, page_size: 20 })
    violations.value = res.data.violations
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error(e)
  }
}

function goPage(p) {
  page.value = p
  loadViolations()
}

function formatDate(dt) {
  return new Date(dt).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadViolations)
</script>
