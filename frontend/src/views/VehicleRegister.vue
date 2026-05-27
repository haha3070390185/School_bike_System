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
            <span class="text-lg font-bold text-gray-800">车辆登记</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-2xl mx-auto px-4 py-8">
      <!-- Success state -->
      <div v-if="submitted" class="text-center">
        <div class="bg-white rounded-2xl border border-gray-100 p-8">
          <div class="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
            </svg>
          </div>
          <h2 class="text-xl font-bold text-gray-800 mb-2">登记成功！</h2>
          <p class="text-gray-500 mb-6">您的车辆已提交审核，以下是您的电子凭证二维码</p>
          <div class="inline-block p-4 bg-white border-2 border-gray-200 rounded-xl mb-6">
            <img :src="registeredVehicle.qr_code_url" alt="车辆二维码" class="w-48 h-48"/>
          </div>
          <div class="text-sm text-gray-500 mb-6">
            <p>车牌号：{{ registeredVehicle.plate_number }}</p>
            <p>状态：<span class="text-amber-600 font-medium">{{ registeredVehicle.status }}</span></p>
          </div>
          <div class="flex gap-3 justify-center">
            <button @click="$router.push('/vehicles')" class="px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
              查看我的车辆
            </button>
            <button @click="resetForm" class="px-6 py-2.5 border border-gray-200 text-gray-600 rounded-lg hover:bg-gray-50 transition-colors">
              继续登记
            </button>
          </div>
        </div>
      </div>

      <!-- Form steps -->
      <div v-else>
        <!-- Step indicator -->
        <div class="flex items-center justify-center mb-8">
          <div v-for="(step, index) in steps" :key="index" class="flex items-center">
            <div class="flex flex-col items-center">
              <div
                :class="[
                  'w-10 h-10 rounded-full flex items-center justify-center text-sm font-semibold transition-all',
                  currentStep > index ? 'bg-green-500 text-white' :
                  currentStep === index ? 'bg-blue-600 text-white ring-4 ring-blue-100' :
                  'bg-gray-200 text-gray-500'
                ]"
              >
                <svg v-if="currentStep > index" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
                </svg>
                <span v-else>{{ index + 1 }}</span>
              </div>
              <span class="text-xs mt-1.5" :class="currentStep >= index ? 'text-gray-700' : 'text-gray-400'">{{ step }}</span>
            </div>
            <div v-if="index < steps.length - 1" :class="['w-16 h-0.5 mx-2 mb-5', currentStep > index ? 'bg-green-500' : 'bg-gray-200']"></div>
          </div>
        </div>

        <!-- Step 1: Basic info -->
        <div v-show="currentStep === 0" class="bg-white rounded-2xl border border-gray-100 p-6">
          <h3 class="text-lg font-semibold text-gray-800 mb-6">基本信息</h3>
          <div class="space-y-5">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1.5">车牌号 <span class="text-red-500">*</span></label>
              <input
                v-model="form.plate_number"
                type="text"
                placeholder="请输入车牌号"
                class="w-full px-4 py-2.5 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-100 focus:border-blue-400 transition-all outline-none"
              />
              <p v-if="errors.plate_number" class="text-red-500 text-xs mt-1">{{ errors.plate_number }}</p>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1.5">车辆类型 <span class="text-red-500">*</span></label>
              <select
                v-model="form.vehicle_type"
                class="w-full px-4 py-2.5 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-100 focus:border-blue-400 transition-all outline-none appearance-none bg-white"
              >
                <option value="">请选择车辆类型</option>
                <option value="电动自行车">电动自行车</option>
                <option value="电动摩托车">电动摩托车</option>
                <option value="电动滑板车">电动滑板车</option>
              </select>
              <p v-if="errors.vehicle_type" class="text-red-500 text-xs mt-1">{{ errors.vehicle_type }}</p>
            </div>
          </div>
        </div>

        <!-- Step 2: Battery info -->
        <div v-show="currentStep === 1" class="bg-white rounded-2xl border border-gray-100 p-6">
          <h3 class="text-lg font-semibold text-gray-800 mb-6">电池信息</h3>
          <div class="space-y-5">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1.5">电池类型 <span class="text-red-500">*</span></label>
              <select
                v-model="form.battery_type"
                @change="onBatteryTypeChange"
                class="w-full px-4 py-2.5 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-100 focus:border-blue-400 transition-all outline-none appearance-none bg-white"
              >
                <option value="">请选择电池类型</option>
                <option value="铅酸电池">铅酸电池</option>
                <option value="锂电池">锂电池</option>
              </select>
              <p v-if="errors.battery_type" class="text-red-500 text-xs mt-1">{{ errors.battery_type }}</p>
            </div>

            <div v-if="form.is_lithium" class="p-4 bg-amber-50 border border-amber-200 rounded-xl">
              <div class="flex gap-3">
                <svg class="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"/>
                </svg>
                <div>
                  <p class="text-sm font-medium text-amber-800">锂电池安全提示</p>
                  <p class="text-xs text-amber-700 mt-1">锂电池车辆需遵守校园充电管理规定，仅限在指定充电区域充电，禁止在宿舍、教学楼等室内场所充电。</p>
                </div>
              </div>
            </div>

            <div class="flex items-center gap-3 p-4 bg-gray-50 rounded-xl">
              <input
                type="checkbox"
                v-model="form.is_lithium"
                id="lithium-confirm"
                class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                :disabled="form.battery_type !== '锂电池'"
              />
              <label for="lithium-confirm" class="text-sm text-gray-700">确认车辆使用锂电池</label>
            </div>
          </div>
        </div>

        <!-- Step 3: Photo upload -->
        <div v-show="currentStep === 2" class="bg-white rounded-2xl border border-gray-100 p-6">
          <h3 class="text-lg font-semibold text-gray-800 mb-6">车辆照片</h3>
          <div class="space-y-5">
            <div
              @click="triggerFileInput"
              @dragover.prevent="isDragging = true"
              @dragleave="isDragging = false"
              @drop.prevent="handleDrop"
              :class="[
                'border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all',
                isDragging ? 'border-blue-400 bg-blue-50' : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
              ]"
            >
              <div v-if="!photoPreview">
                <svg class="w-12 h-12 text-gray-300 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                </svg>
                <p class="text-sm text-gray-500">点击或拖拽上传车辆照片</p>
                <p class="text-xs text-gray-400 mt-1">支持 JPG、PNG 格式，最大 5MB</p>
              </div>
              <div v-else class="relative">
                <img :src="photoPreview" class="max-h-64 mx-auto rounded-lg"/>
                <button
                  @click.stop="removePhoto"
                  class="absolute top-2 right-2 w-8 h-8 bg-red-500 text-white rounded-full flex items-center justify-center hover:bg-red-600 transition-colors"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                  </svg>
                </button>
              </div>
            </div>
            <input ref="fileInput" type="file" accept="image/*" class="hidden" @change="handleFileSelect"/>
            <p v-if="errors.photo" class="text-red-500 text-xs">{{ errors.photo }}</p>
          </div>
        </div>

        <!-- Navigation buttons -->
        <div class="flex justify-between mt-6">
          <button
            v-if="currentStep > 0"
            @click="prevStep"
            class="px-6 py-2.5 border border-gray-200 text-gray-600 rounded-lg hover:bg-gray-50 transition-colors"
          >
            上一步
          </button>
          <div v-else></div>
          <button
            v-if="currentStep < steps.length - 1"
            @click="nextStep"
            class="px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            下一步
          </button>
          <button
            v-else
            @click="submitForm"
            :disabled="submitting"
            class="px-6 py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            <svg v-if="submitting" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
            </svg>
            {{ submitting ? '提交中...' : '提交登记' }}
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { registerVehicle } from '../api/vehicle'

const steps = ['基本信息', '电池信息', '车辆照片']
const currentStep = ref(0)
const submitted = ref(false)
const submitting = ref(false)
const isDragging = ref(false)
const fileInput = ref(null)
const photoFile = ref(null)
const photoPreview = ref(null)
const registeredVehicle = ref(null)

const form = reactive({
  plate_number: '',
  vehicle_type: '',
  battery_type: '',
  is_lithium: false,
})

const errors = reactive({
  plate_number: '',
  vehicle_type: '',
  battery_type: '',
  photo: '',
})

function onBatteryTypeChange() {
  form.is_lithium = form.battery_type === '锂电池'
}

function validateStep(step) {
  let valid = true
  if (step === 0) {
    errors.plate_number = ''
    errors.vehicle_type = ''
    if (!form.plate_number.trim()) {
      errors.plate_number = '请输入车牌号'
      valid = false
    }
    if (!form.vehicle_type) {
      errors.vehicle_type = '请选择车辆类型'
      valid = false
    }
  } else if (step === 1) {
    errors.battery_type = ''
    if (!form.battery_type) {
      errors.battery_type = '请选择电池类型'
      valid = false
    }
  } else if (step === 2) {
    errors.photo = ''
    if (!photoFile.value) {
      errors.photo = '请上传车辆照片'
      valid = false
    }
  }
  return valid
}

function nextStep() {
  if (validateStep(currentStep.value)) {
    currentStep.value++
  }
}

function prevStep() {
  currentStep.value--
}

function triggerFileInput() {
  if (!photoPreview.value) {
    fileInput.value.click()
  }
}

function handleFileSelect(e) {
  const file = e.target.files[0]
  if (file) processFile(file)
}

function handleDrop(e) {
  isDragging.value = false
  const file = e.dataTransfer.files[0]
  if (file) processFile(file)
}

function processFile(file) {
  if (!file.type.startsWith('image/')) {
    errors.photo = '请上传图片格式文件'
    return
  }
  if (file.size > 5 * 1024 * 1024) {
    errors.photo = '图片大小不能超过 5MB'
    return
  }
  errors.photo = ''
  photoFile.value = file
  const reader = new FileReader()
  reader.onload = (e) => { photoPreview.value = e.target.result }
  reader.readAsDataURL(file)
}

function removePhoto() {
  photoFile.value = null
  photoPreview.value = null
  fileInput.value.value = ''
}

async function submitForm() {
  if (!validateStep(2)) return
  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('plate_number', form.plate_number)
    formData.append('vehicle_type', form.vehicle_type)
    formData.append('battery_type', form.battery_type)
    formData.append('is_lithium', form.is_lithium)
    formData.append('photo', photoFile.value)

    const { data } = await registerVehicle(formData)
    registeredVehicle.value = data
    submitted.value = true
  } catch (error) {
    const msg = error.response?.data?.detail || '登记失败，请重试'
    alert(msg)
  } finally {
    submitting.value = false
  }
}

function resetForm() {
  form.plate_number = ''
  form.vehicle_type = ''
  form.battery_type = ''
  form.is_lithium = false
  photoFile.value = null
  photoPreview.value = null
  submitted.value = false
  currentStep.value = 0
  registeredVehicle.value = null
}
</script>
