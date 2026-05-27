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
            <span class="text-lg font-bold text-gray-800">待审核列表</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Filters -->
      <div class="bg-white rounded-xl border border-gray-100 p-5 mb-6">
        <div class="flex flex-wrap items-end gap-4">
          <div class="flex-1 min-w-[180px]">
            <label class="block text-sm text-gray-600 mb-1">学号/工号</label>
            <input
              v-model="filters.owner_id"
              type="text"
              placeholder="输入学号或工号"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div class="min-w-[160px]">
            <label class="block text-sm text-gray-600 mb-1">开始日期</label>
            <input
              v-model="filters.start_date"
              type="date"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div class="min-w-[160px]">
            <label class="block text-sm text-gray-600 mb-1">结束日期</label>
            <input
              v-model="filters.end_date"
              type="date"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div class="flex gap-2">
            <button
              @click="handleSearch"
              class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
            >
              筛选
            </button>
            <button
              @click="handleReset"
              class="px-4 py-2 bg-gray-100 text-gray-600 text-sm rounded-lg hover:bg-gray-200 transition-colors"
            >
              重置
            </button>
          </div>
        </div>
      </div>

      <!-- Table -->
      <div class="bg-white rounded-xl border border-gray-100 overflow-hidden">
        <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
          <h2 class="text-base font-semibold text-gray-800">待审核车辆</h2>
          <span class="text-xs bg-amber-100 text-amber-700 px-2.5 py-1 rounded-full font-medium">{{ total }} 条待处理</span>
        </div>

        <div v-if="loading" class="flex items-center justify-center py-20">
          <div class="w-8 h-8 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></div>
        </div>

        <div v-else-if="vehicles.length === 0" class="flex flex-col items-center justify-center py-20 text-gray-400">
          <svg class="w-16 h-16 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
          </svg>
          <p>暂无待审核记录</p>
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="text-left py-3 px-4 text-gray-500 font-medium">车辆照片</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">学号/工号</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">车牌号</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">车辆类型</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">电池类型</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">锂电池</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">申请时间</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="v in vehicles" :key="v.id" class="border-b border-gray-50 hover:bg-gray-50/50 transition-colors">
                <td class="py-3 px-4">
                  <img
                    v-if="v.photo_url"
                    :src="v.photo_url"
                    alt="车辆照片"
                    class="w-14 h-14 object-cover rounded-lg border border-gray-200 cursor-pointer hover:opacity-80 transition-opacity"
                    @click="openPreview(v.photo_url)"
                  />
                  <div v-else class="w-14 h-14 bg-gray-100 rounded-lg flex items-center justify-center">
                    <svg class="w-6 h-6 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                    </svg>
                  </div>
                </td>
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
                  <div class="flex gap-2">
                    <button
                      @click="handleApprove(v)"
                      class="px-3 py-1 bg-green-50 text-green-700 text-xs font-medium rounded-md hover:bg-green-100 transition-colors"
                    >
                      通过
                    </button>
                    <button
                      @click="openRejectModal(v)"
                      class="px-3 py-1 bg-red-50 text-red-600 text-xs font-medium rounded-md hover:bg-red-100 transition-colors"
                    >
                      驳回
                    </button>
                  </div>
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

    <!-- Photo Preview Modal -->
    <div v-if="previewUrl" class="fixed inset-0 z-[100] flex items-center justify-center" @click="closePreview">
      <div class="absolute inset-0 bg-black/60"></div>
      <div class="relative max-w-3xl max-h-[85vh] mx-4">
        <img :src="previewUrl" alt="车辆照片预览" class="max-w-full max-h-[85vh] object-contain rounded-xl shadow-2xl" />
        <button @click="closePreview" class="absolute -top-3 -right-3 w-8 h-8 bg-white rounded-full shadow-lg flex items-center justify-center text-gray-500 hover:text-gray-800 transition-colors">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Approve Confirm Modal -->
    <div v-if="showApproveModal" class="fixed inset-0 z-[100] flex items-center justify-center">
      <div class="absolute inset-0 bg-black/40" @click="closeApproveModal"></div>
      <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-sm mx-4 p-6">
        <div class="flex flex-col items-center text-center">
          <div class="w-14 h-14 bg-green-50 rounded-full flex items-center justify-center mb-4">
            <svg class="w-7 h-7 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
            </svg>
          </div>
          <h3 class="text-lg font-semibold text-gray-800 mb-2">确认通过</h3>
          <p class="text-sm text-gray-500">确认通过车辆 <span class="font-medium text-gray-700">{{ approveTarget?.plate_number }}</span> 的登记申请？</p>
        </div>
        <div class="flex justify-end gap-3 mt-6">
          <button
            @click="closeApproveModal"
            class="px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors"
          >
            取消
          </button>
          <button
            @click="confirmApprove"
            :disabled="submitting"
            class="px-4 py-2 text-sm text-white bg-green-600 rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            确认通过
          </button>
        </div>
      </div>
    </div>

    <!-- Reject Modal -->
    <div v-if="showRejectModal" class="fixed inset-0 z-[100] flex items-center justify-center">
      <div class="absolute inset-0 bg-black/40" @click="closeRejectModal"></div>
      <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-md mx-4 p-6">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-red-50 rounded-full flex items-center justify-center flex-shrink-0">
            <svg class="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </div>
          <div>
            <h3 class="text-lg font-semibold text-gray-800">驳回申请</h3>
            <p class="text-xs text-gray-400">车牌号：{{ rejectTarget?.plate_number }}</p>
          </div>
        </div>
        <p class="text-sm text-gray-500 mb-3">请填写驳回原因，该原因将反馈给申请人：</p>
        <textarea
          v-model="rejectReason"
          rows="4"
          placeholder="请输入驳回原因..."
          class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-red-400 focus:border-transparent resize-none"
        ></textarea>
        <div class="flex justify-end gap-3 mt-4">
          <button
            @click="closeRejectModal"
            class="px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors"
          >
            取消
          </button>
          <button
            @click="handleReject"
            :disabled="!rejectReason.trim() || submitting"
            class="px-4 py-2 text-sm text-white bg-red-600 rounded-lg hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            确认驳回
          </button>
        </div>
      </div>
    </div>

    <!-- Toast Notification -->
    <Transition
      enter-active-class="transition duration-300 ease-out"
      enter-from-class="translate-y-2 opacity-0"
      enter-to-class="translate-y-0 opacity-100"
      leave-active-class="transition duration-200 ease-in"
      leave-from-class="translate-y-0 opacity-100"
      leave-to-class="translate-y-2 opacity-0"
    >
      <div v-if="toast.show" class="fixed bottom-6 right-6 z-[200] max-w-sm">
        <div :class="[
          'flex items-center gap-3 px-4 py-3 rounded-xl shadow-lg border',
          toast.type === 'success' ? 'bg-green-50 border-green-200 text-green-800' : 'bg-red-50 border-red-200 text-red-800'
        ]">
          <svg v-if="toast.type === 'success'" class="w-5 h-5 text-green-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <svg v-else class="w-5 h-5 text-red-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <p class="text-sm font-medium">{{ toast.message }}</p>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getPendingVehicles, auditVehicle } from '../api/vehicle'

const vehicles = ref([])
const loading = ref(false)
const submitting = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const totalPages = ref(0)

const filters = reactive({
  owner_id: '',
  start_date: '',
  end_date: '',
})

const showRejectModal = ref(false)
const rejectTarget = ref(null)
const rejectReason = ref('')
const previewUrl = ref('')

const showApproveModal = ref(false)
const approveTarget = ref(null)

const toast = reactive({ show: false, message: '', type: 'success' })

function showToast(message, type = 'success') {
  toast.show = true
  toast.message = message
  toast.type = type
  setTimeout(() => { toast.show = false }, 3000)
}

function openPreview(url) {
  previewUrl.value = url
}

function closePreview() {
  previewUrl.value = ''
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' })
}

async function fetchList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (filters.owner_id) params.owner_id = filters.owner_id
    if (filters.start_date) params.start_date = filters.start_date
    if (filters.end_date) params.end_date = filters.end_date

    const res = await getPendingVehicles(params)
    vehicles.value = res.data.vehicles
    total.value = res.data.total
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error('加载待审核列表失败', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchList()
}

function handleReset() {
  filters.owner_id = ''
  filters.start_date = ''
  filters.end_date = ''
  page.value = 1
  fetchList()
}

function goPage(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  fetchList()
}

function handleApprove(vehicle) {
  approveTarget.value = vehicle
  showApproveModal.value = true
}

function closeApproveModal() {
  showApproveModal.value = false
  approveTarget.value = null
}

async function confirmApprove() {
  submitting.value = true
  try {
    await auditVehicle(approveTarget.value.id, { status: '已通过' })
    closeApproveModal()
    showToast('审核通过成功')
    fetchList()
  } catch (e) {
    closeApproveModal()
    showToast('操作失败：' + (e.response?.data?.detail || '未知错误'), 'error')
  } finally {
    submitting.value = false
  }
}

function openRejectModal(vehicle) {
  rejectTarget.value = vehicle
  rejectReason.value = ''
  showRejectModal.value = true
}

function closeRejectModal() {
  showRejectModal.value = false
  rejectTarget.value = null
  rejectReason.value = ''
}

async function handleReject() {
  if (!rejectReason.value.trim()) return
  submitting.value = true
  try {
    await auditVehicle(rejectTarget.value.id, { status: '已驳回', reason: rejectReason.value.trim() })
    closeRejectModal()
    showToast('已驳回该申请')
    fetchList()
  } catch (e) {
    closeRejectModal()
    showToast('操作失败：' + (e.response?.data?.detail || '未知错误'), 'error')
  } finally {
    submitting.value = false
  }
}

onMounted(fetchList)
</script>
