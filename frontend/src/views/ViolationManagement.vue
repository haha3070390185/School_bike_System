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
            <span class="text-lg font-bold text-gray-800">违规处理</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Create violation form -->
      <div class="bg-white rounded-xl border border-gray-100 p-6 mb-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">新增违规记录</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">搜索车辆（车牌号或学号）</label>
            <div class="flex gap-2">
              <input v-model="searchKeyword" type="text" placeholder="输入车牌号或学号搜索"
                class="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
              <button @click="searchVehicle" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700">搜索</button>
            </div>
            <div v-if="searchResults.length > 0" class="mt-2 border border-gray-200 rounded-lg max-h-40 overflow-y-auto">
              <div v-for="v in searchResults" :key="v.id"
                @click="selectVehicle(v)"
                class="px-3 py-2 hover:bg-indigo-50 cursor-pointer text-sm border-b last:border-b-0"
                :class="{ 'bg-indigo-50': selectedVehicle?.id === v.id }">
                <span class="font-medium">{{ v.plate_number }}</span>
                <span class="text-gray-500 ml-2">{{ v.owner_id }}</span>
                <span class="text-gray-400 ml-2">{{ v.vehicle_type }}</span>
              </div>
            </div>
            <p v-if="selectedVehicle" class="mt-2 text-sm text-green-600">
              已选择：{{ selectedVehicle.plate_number }} ({{ selectedVehicle.owner_id }})
            </p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">违规类型</label>
            <select v-model="form.violation_type" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
              <option value="">请选择</option>
              <option value="超速行驶">超速行驶</option>
              <option value="违规停放">违规停放</option>
              <option value="未佩戴头盔">未佩戴头盔</option>
              <option value="闯红灯">闯红灯</option>
              <option value="逆行">逆行</option>
              <option value="载人行驶">载人行驶</option>
              <option value="其他">其他</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">严重程度</label>
            <select v-model="form.severity" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
              <option value="">请选择</option>
              <option value="一般">一般</option>
              <option value="严重">严重</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">违规地点</label>
            <input v-model="form.location" type="text" placeholder="如：教学区、宿舍区"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div class="md:col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">详细描述</label>
            <textarea v-model="form.description" rows="2" placeholder="选填，补充说明"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"></textarea>
          </div>
        </div>
        <div class="mt-4 flex justify-end">
          <button @click="submitViolation" :disabled="submitting"
            class="px-6 py-2 bg-red-600 text-white text-sm rounded-lg hover:bg-red-700 disabled:opacity-50">
            {{ submitting ? '提交中...' : '提交违规记录' }}
          </button>
        </div>
        <p v-if="submitMessage" class="mt-2 text-sm" :class="submitSuccess ? 'text-green-600' : 'text-red-600'">{{ submitMessage }}</p>
      </div>

      <!-- Violation list -->
      <div class="bg-white rounded-xl border border-gray-100 p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-semibold text-gray-800">违规记录列表</h2>
          <div class="flex gap-2">
            <input v-model="listKeyword" type="text" placeholder="搜索车牌号/学号"
              class="px-3 py-1.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
            <select v-model="listSeverity" class="px-3 py-1.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500">
              <option value="">全部程度</option>
              <option value="一般">一般</option>
              <option value="严重">严重</option>
            </select>
            <button @click="loadViolations" class="px-3 py-1.5 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">筛选</button>
          </div>
        </div>

        <div v-if="violations.length === 0" class="text-center py-8 text-gray-400 text-sm">暂无违规记录</div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-gray-100">
                <th class="text-left py-3 px-2 font-medium text-gray-600">车牌号</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">学号</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">违规类型</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">程度</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">地点</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">时间</th>
                <th class="text-left py-3 px-2 font-medium text-gray-600">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="v in violations" :key="v.id" class="border-b border-gray-50 hover:bg-gray-50">
                <td class="py-3 px-2 font-medium">{{ v.plate_number }}</td>
                <td class="py-3 px-2">{{ v.owner_id }}</td>
                <td class="py-3 px-2">{{ v.violation_type }}</td>
                <td class="py-3 px-2">
                  <span :class="v.severity === '严重' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700'"
                    class="px-2 py-0.5 rounded text-xs font-medium">{{ v.severity }}</span>
                </td>
                <td class="py-3 px-2 text-gray-500">{{ v.location }}</td>
                <td class="py-3 px-2 text-gray-400">{{ formatDate(v.created_at) }}</td>
                <td class="py-3 px-2">
                  <button @click="handleDelete(v.id)" class="text-red-500 hover:text-red-700 text-xs">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="flex items-center justify-center gap-2 mt-4">
          <button @click="goPage(page - 1)" :disabled="page <= 1" class="px-3 py-1 rounded border text-sm disabled:opacity-50">上一页</button>
          <span class="text-sm text-gray-600">{{ page }} / {{ totalPages }}</span>
          <button @click="goPage(page + 1)" :disabled="page >= totalPages" class="px-3 py-1 rounded border text-sm disabled:opacity-50">下一页</button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getApprovedVehicles } from '../api/vehicle'
import { createViolation, getViolationsAdmin, deleteViolation } from '../api/violation'

const searchKeyword = ref('')
const searchResults = ref([])
const selectedVehicle = ref(null)
const form = ref({
  violation_type: '',
  severity: '',
  location: '',
  description: '',
})
const submitting = ref(false)
const submitMessage = ref('')
const submitSuccess = ref(false)

const violations = ref([])
const page = ref(1)
const totalPages = ref(1)
const listKeyword = ref('')
const listSeverity = ref('')

async function searchVehicle() {
  if (!searchKeyword.value.trim()) return
  try {
    const res = await getApprovedVehicles({ keyword: searchKeyword.value, page: 1, page_size: 20 })
    searchResults.value = res.data.vehicles
  } catch (e) {
    searchResults.value = []
  }
}

function selectVehicle(v) {
  selectedVehicle.value = v
}

async function submitViolation() {
  if (!selectedVehicle.value) { submitMessage.value = '请先选择车辆'; submitSuccess.value = false; return }
  if (!form.value.violation_type) { submitMessage.value = '请选择违规类型'; submitSuccess.value = false; return }
  if (!form.value.severity) { submitMessage.value = '请选择严重程度'; submitSuccess.value = false; return }
  if (!form.value.location) { submitMessage.value = '请填写违规地点'; submitSuccess.value = false; return }

  submitting.value = true
  submitMessage.value = ''
  try {
    await createViolation({
      vehicle_id: selectedVehicle.value.id,
      violation_type: form.value.violation_type,
      severity: form.value.severity,
      location: form.value.location,
      description: form.value.description,
    })
    submitMessage.value = '违规记录已提交'
    submitSuccess.value = true
    selectedVehicle.value = null
    searchResults.value = []
    searchKeyword.value = ''
    form.value = { violation_type: '', severity: '', location: '', description: '' }
    loadViolations()
  } catch (e) {
    submitMessage.value = e.response?.data?.detail || '提交失败'
    submitSuccess.value = false
  } finally {
    submitting.value = false
  }
}

async function loadViolations() {
  try {
    const res = await getViolationsAdmin({
      page: page.value,
      page_size: 10,
      keyword: listKeyword.value || undefined,
      severity: listSeverity.value || undefined,
    })
    violations.value = res.data.violations
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error(e)
  }
}

async function handleDelete(id) {
  if (!confirm('确定删除此违规记录？')) return
  try {
    await deleteViolation(id)
    loadViolations()
  } catch (e) {
    alert(e.response?.data?.detail || '删除失败')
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
