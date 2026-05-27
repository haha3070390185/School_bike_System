<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Top navigation -->
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <button @click="$router.push('/admin')" class="flex items-center gap-2 text-gray-500 hover:text-gray-700 transition-colors">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
              </svg>
              <span class="text-sm">返回</span>
            </button>
            <div class="w-px h-6 bg-gray-200"></div>
            <span class="text-lg font-bold text-gray-800">系统设置</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Tabs -->
      <div class="flex gap-1 bg-white rounded-xl border border-gray-100 p-1 mb-6">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          @click="activeTab = tab.key"
          class="flex-1 px-4 py-2.5 text-sm font-medium rounded-lg transition-colors"
          :class="activeTab === tab.key ? 'bg-indigo-600 text-white' : 'text-gray-600 hover:bg-gray-50'"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Parking zones tab -->
      <div v-if="activeTab === 'parking'" class="space-y-6">
        <div class="bg-white rounded-xl border border-gray-100 p-6">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-lg font-semibold text-gray-800">停放区域管理</h2>
            <button @click="openZoneForm()" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              添加区域
            </button>
          </div>
          <div v-if="parkingZones.length === 0" class="text-center py-8 text-gray-400 text-sm">
            暂未设置停放区域
          </div>
          <div v-else class="space-y-3">
            <div v-for="zone in parkingZones" :key="zone.id" class="flex items-center justify-between p-4 border border-gray-100 rounded-lg hover:border-gray-200 transition-colors">
              <div class="flex-1">
                <div class="flex items-center gap-2">
                  <h3 class="text-sm font-medium text-gray-800">{{ zone.name }}</h3>
                  <span class="text-xs px-2 py-0.5 rounded-full" :class="zone.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">
                    {{ zone.is_active ? '开放' : '关闭' }}
                  </span>
                </div>
                <p class="text-xs text-gray-500 mt-1">{{ zone.location }}</p>
                <div class="flex gap-4 mt-1 text-xs text-gray-400">
                  <span v-if="zone.capacity">容量：{{ zone.capacity }} 辆</span>
                  <span>时间：{{ zone.open_time }}</span>
                </div>
              </div>
              <div class="flex items-center gap-2">
                <button @click="openZoneForm(zone)" class="px-3 py-1.5 text-xs text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors">编辑</button>
                <button @click="handleDeleteZone(zone.id)" class="px-3 py-1.5 text-xs text-red-600 hover:bg-red-50 rounded-lg transition-colors">删除</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Violation types tab -->
      <div v-if="activeTab === 'violations'" class="space-y-6">
        <div class="bg-white rounded-xl border border-gray-100 p-6">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-lg font-semibold text-gray-800">违规类型管理</h2>
            <button @click="addViolationType" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              添加类型
            </button>
          </div>
          <div class="space-y-2">
            <div v-for="(type, index) in violationTypes" :key="index" class="flex items-center gap-3 p-3 border border-gray-100 rounded-lg">
              <div class="w-8 h-8 bg-red-50 rounded-lg flex items-center justify-center flex-shrink-0">
                <span class="text-xs font-medium text-red-600">{{ index + 1 }}</span>
              </div>
              <input
                v-model="violationTypes[index]"
                class="flex-1 text-sm text-gray-700 bg-transparent border-none outline-none focus:ring-0"
                placeholder="输入违规类型名称"
              />
              <button @click="removeViolationType(index)" class="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                </svg>
              </button>
            </div>
          </div>
          <div class="mt-4 flex justify-end">
            <button @click="saveViolationTypes" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              保存修改
            </button>
          </div>
        </div>
      </div>

      <!-- System basic settings tab -->
      <div v-if="activeTab === 'basic'" class="space-y-6">
        <div class="bg-white rounded-xl border border-gray-100 p-6">
          <h2 class="text-lg font-semibold text-gray-800 mb-4">基础信息设置</h2>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">系统名称</label>
              <input v-model="systemSettings.system_name" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">校园名称</label>
              <input v-model="systemSettings.campus_name" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">联系电话</label>
              <input v-model="systemSettings.contact_phone" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">联系邮箱</label>
              <input v-model="systemSettings.contact_email" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">每人最多车辆数</label>
              <input v-model="systemSettings.max_vehicles_per_user" type="number" min="1" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">校园限速(km/h)</label>
              <input v-model="systemSettings.speed_limit" type="number" min="5" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">教学区限速(km/h)</label>
              <input v-model="systemSettings.teaching_area_speed_limit" type="number" min="5" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
            </div>
          </div>
          <div class="mt-6 flex justify-end">
            <button @click="saveSettings" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              保存设置
            </button>
          </div>
        </div>
      </div>

      <!-- Zone form modal -->
      <div v-if="showZoneForm" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="showZoneForm = false">
        <div class="bg-white rounded-xl max-w-md w-full p-6">
          <h2 class="text-lg font-bold text-gray-800 mb-4">{{ editingZone ? '编辑停放区域' : '添加停放区域' }}</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">区域名称 *</label>
              <input v-model="zoneForm.name" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" placeholder="如：图书馆北侧停车区" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">位置描述 *</label>
              <input v-model="zoneForm.location" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" placeholder="如：图书馆北门出口左侧50米" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">备注说明</label>
              <input v-model="zoneForm.description" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" placeholder="可选" />
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">容纳数量</label>
                <input v-model.number="zoneForm.capacity" type="number" min="0" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">开放时间</label>
                <input v-model="zoneForm.open_time" class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent" placeholder="如：6:00-22:00" />
              </div>
            </div>
            <div class="flex items-center gap-2">
              <input type="checkbox" v-model="zoneForm.is_active" id="zone-active" class="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500" />
              <label for="zone-active" class="text-sm text-gray-700">启用该区域</label>
            </div>
          </div>
          <div class="mt-6 flex justify-end gap-3">
            <button @click="showZoneForm = false" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">取消</button>
            <button @click="saveZone" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700">保存</button>
          </div>
        </div>
      </div>

      <!-- Toast -->
      <div v-if="toast" class="fixed top-20 right-4 z-50 px-4 py-3 rounded-lg text-sm text-white shadow-lg transition-all"
        :class="toast.type === 'success' ? 'bg-green-600' : 'bg-red-600'">
        {{ toast.message }}
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getParkingZones, createParkingZone, updateParkingZone, deleteParkingZone } from '../api/parking'
import { getSettings, updateSettings, getViolationTypes, updateViolationTypes } from '../api/settings'

const tabs = [
  { key: 'parking', label: '停放区域' },
  { key: 'violations', label: '违规类型' },
  { key: 'basic', label: '基础设置' },
]

const activeTab = ref('parking')
const toast = ref(null)

const parkingZones = ref([])
const showZoneForm = ref(false)
const editingZone = ref(null)
const zoneForm = ref({
  name: '',
  location: '',
  description: '',
  capacity: 0,
  open_time: '全天开放',
  is_active: true,
})

const violationTypes = ref([])
const systemSettings = ref({
  system_name: '',
  campus_name: '',
  contact_phone: '',
  contact_email: '',
  max_vehicles_per_user: '3',
  speed_limit: '15',
  teaching_area_speed_limit: '10',
})

function showToast(message, type = 'success') {
  toast.value = { message, type }
  setTimeout(() => { toast.value = null }, 2000)
}

async function loadParkingZones() {
  try {
    const res = await getParkingZones()
    parkingZones.value = res.data.zones
  } catch (e) {
    console.error(e)
  }
}

function openZoneForm(zone = null) {
  editingZone.value = zone
  if (zone) {
    zoneForm.value = { name: zone.name, location: zone.location, description: zone.description, capacity: zone.capacity, open_time: zone.open_time, is_active: zone.is_active }
  } else {
    zoneForm.value = { name: '', location: '', description: '', capacity: 0, open_time: '全天开放', is_active: true }
  }
  showZoneForm.value = true
}

async function saveZone() {
  if (!zoneForm.value.name || !zoneForm.value.location) {
    showToast('请填写区域名称和位置', 'error')
    return
  }
  try {
    if (editingZone.value) {
      await updateParkingZone(editingZone.value.id, zoneForm.value)
      showToast('停放区域已更新')
    } else {
      await createParkingZone(zoneForm.value)
      showToast('停放区域已添加')
    }
    showZoneForm.value = false
    await loadParkingZones()
  } catch (e) {
    showToast('操作失败', 'error')
  }
}

async function handleDeleteZone(id) {
  if (!confirm('确定要删除该停放区域吗？')) return
  try {
    await deleteParkingZone(id)
    showToast('停放区域已删除')
    await loadParkingZones()
  } catch (e) {
    showToast('删除失败', 'error')
  }
}

async function loadViolationTypes() {
  try {
    const res = await getViolationTypes()
    violationTypes.value = res.data.types
  } catch (e) {
    console.error(e)
  }
}

function addViolationType() {
  violationTypes.value.push('')
}

function removeViolationType(index) {
  violationTypes.value.splice(index, 1)
}

async function saveViolationTypes() {
  const filtered = violationTypes.value.filter(t => t.trim())
  if (filtered.length === 0) {
    showToast('至少保留一个违规类型', 'error')
    return
  }
  try {
    await updateViolationTypes(filtered)
    violationTypes.value = filtered
    showToast('违规类型已保存')
  } catch (e) {
    showToast('保存失败', 'error')
  }
}

async function loadSettings() {
  try {
    const res = await getSettings()
    systemSettings.value = { ...systemSettings.value, ...res.data.settings }
  } catch (e) {
    console.error(e)
  }
}

async function saveSettings() {
  try {
    await updateSettings({ settings: systemSettings.value })
    showToast('设置已保存')
  } catch (e) {
    showToast('保存失败', 'error')
  }
}

onMounted(() => {
  loadParkingZones()
  loadViolationTypes()
  loadSettings()
})
</script>
