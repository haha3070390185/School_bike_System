<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Top navigation -->
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <button @click="$router.push('/dashboard')" class="text-gray-400 hover:text-gray-600">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
              </svg>
            </button>
            <span class="text-lg font-bold text-gray-800">我的车辆</span>
          </div>
          <button @click="$router.push('/vehicle/register')" class="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors">
            登记新车辆
          </button>
        </div>
      </div>
    </nav>

    <main class="max-w-4xl mx-auto px-4 py-8">
      <!-- Loading -->
      <div v-if="loading" class="text-center py-16">
        <svg class="w-8 h-8 animate-spin text-blue-600 mx-auto" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
        </svg>
        <p class="text-gray-500 mt-3">加载中...</p>
      </div>

      <!-- Empty state -->
      <div v-else-if="vehicles.length === 0" class="text-center py-16">
        <div class="w-20 h-20 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-10 h-10 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-gray-700 mb-2">暂无登记车辆</h3>
        <p class="text-gray-500 mb-6">您还没有登记任何车辆，点击下方按钮开始登记</p>
        <button @click="$router.push('/vehicle/register')" class="px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
          登记车辆
        </button>
      </div>

      <!-- Vehicle list -->
      <div v-else class="space-y-4">
        <div v-for="vehicle in vehicles" :key="vehicle.id" class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow">
          <div class="flex items-start justify-between">
            <div class="flex gap-4">
              <div class="w-20 h-20 rounded-lg overflow-hidden bg-gray-100 flex-shrink-0">
                <img v-if="vehicle.photo_url" :src="vehicle.photo_url" class="w-full h-full object-cover" alt="车辆照片"/>
                <div v-else class="w-full h-full flex items-center justify-center">
                  <svg class="w-8 h-8 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                  </svg>
                </div>
              </div>
              <div>
                <h3 class="font-semibold text-gray-800">{{ vehicle.plate_number }}</h3>
                <p class="text-sm text-gray-500 mt-0.5">{{ vehicle.vehicle_type }} · {{ vehicle.battery_type }}</p>
                <div class="flex items-center gap-2 mt-2">
                  <span
                    :class="[
                      'text-xs px-2 py-0.5 rounded-full font-medium',
                      vehicle.status === '已通过' ? 'bg-green-100 text-green-700' :
                      vehicle.status === '已驳回' ? 'bg-red-100 text-red-700' :
                      'bg-amber-100 text-amber-700'
                    ]"
                  >
                    {{ vehicle.status }}
                  </span>
                  <span v-if="vehicle.is_lithium" class="text-xs px-2 py-0.5 rounded-full bg-orange-100 text-orange-700 font-medium">
                    锂电池
                  </span>
                </div>
              </div>
            </div>
            <button
              @click="showQRCode(vehicle)"
              class="flex items-center gap-1.5 px-3 py-1.5 text-sm text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z"/>
              </svg>
              <span>二维码</span>
            </button>
          </div>
        </div>
      </div>

      <!-- QR Code Modal -->
      <div v-if="qrModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="qrModal = null">
        <div class="bg-white rounded-2xl p-6 max-w-sm w-full text-center">
          <h3 class="text-lg font-semibold text-gray-800 mb-2">电子凭证二维码</h3>
          <p class="text-sm text-gray-500 mb-4">{{ qrModal.plate_number }}</p>
          <div class="inline-block p-4 bg-gray-50 rounded-xl mb-4">
            <img :src="qrModal.qr_code_url" alt="二维码" class="w-48 h-48"/>
          </div>
          <p class="text-xs text-gray-400 mb-4">扫描二维码可验证车辆登记信息</p>
          <button @click="qrModal = null" class="w-full py-2.5 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors">
            关闭
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getMyVehicles } from '../api/vehicle'

const vehicles = ref([])
const loading = ref(true)
const qrModal = ref(null)

onMounted(async () => {
  try {
    const { data } = await getMyVehicles()
    vehicles.value = data.vehicles
  } catch (error) {
    console.error('获取车辆列表失败', error)
  } finally {
    loading.value = false
  }
})

function showQRCode(vehicle) {
  qrModal.value = vehicle
}
</script>
