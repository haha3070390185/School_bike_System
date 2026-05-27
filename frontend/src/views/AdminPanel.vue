<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Top navigation -->
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 bg-indigo-600 rounded-xl flex items-center justify-center">
              <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 10V3L4 14h7v7l9-11h-7z"/>
              </svg>
            </div>
            <div>
              <span class="text-lg font-bold text-gray-800">校园电动车管理</span>
              <span class="ml-2 text-xs bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full font-medium">管理后台</span>
            </div>
          </div>
          <div class="flex items-center gap-4">
            <div class="flex items-center gap-2 px-3 py-1.5 bg-indigo-50 rounded-lg">
              <svg class="w-4 h-4 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
              </svg>
              <span class="text-sm text-indigo-700 font-medium">{{ authStore.user?.nickname || authStore.user?.username }}</span>
            </div>
            <button
              @click="handleLogout"
              class="flex items-center gap-1.5 px-3 py-1.5 text-sm text-gray-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/>
              </svg>
              <span>退出</span>
            </button>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Overview stats -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div class="bg-white rounded-xl border border-gray-100 p-5">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">注册用户</p>
              <p class="text-3xl font-bold text-gray-800 mt-1">{{ userCount }}</p>
            </div>
            <div class="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center">
              <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"/>
              </svg>
            </div>
          </div>
          <div class="flex items-center gap-1 mt-3">
            <svg class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
            </svg>
            <span class="text-xs text-green-600">+12 本周新增</span>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">已通过车辆</p>
              <p class="text-3xl font-bold text-gray-800 mt-1">{{ approvedCount }}</p>
            </div>
            <div class="w-12 h-12 bg-green-50 rounded-xl flex items-center justify-center">
              <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 10V3L4 14h7v7l9-11h-7z"/>
              </svg>
            </div>
          </div>
          <div class="flex items-center gap-1 mt-3">
            <svg class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/>
            </svg>
            <span class="text-xs text-green-600">审核通过</span>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">待审核</p>
              <p class="text-3xl font-bold text-amber-600 mt-1">{{ pendingCount }}</p>
            </div>
            <div class="w-12 h-12 bg-amber-50 rounded-xl flex items-center justify-center">
              <svg class="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
            </div>
          </div>
          <div class="flex items-center gap-1 mt-3">
            <span class="text-xs text-amber-600">需要处理</span>
          </div>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">违规记录</p>
              <p class="text-3xl font-bold text-red-600 mt-1">{{ violationCount }}</p>
            </div>
            <div class="w-12 h-12 bg-red-50 rounded-xl flex items-center justify-center">
              <svg class="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
              </svg>
            </div>
          </div>
          <div class="flex items-center gap-1 mt-3">
            <span class="text-xs text-red-600">总违规数</span>
          </div>
        </div>
      </div>

      <!-- Main content -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Management modules -->
        <div class="lg:col-span-2 space-y-6">
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h2 class="text-lg font-semibold text-gray-800 mb-4">管理功能</h2>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <button @click="$router.push('/admin/users')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-indigo-200 hover:bg-indigo-50/50 transition-all group">
                <div class="w-14 h-14 bg-indigo-100 rounded-2xl flex items-center justify-center group-hover:bg-indigo-200 transition-colors">
                  <svg class="w-7 h-7 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-indigo-700">用户管理</span>
              </button>

              <button @click="$router.push('/admin/pending')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-green-200 hover:bg-green-50/50 transition-all group">
                <div class="w-14 h-14 bg-green-100 rounded-2xl flex items-center justify-center group-hover:bg-green-200 transition-colors">
                  <svg class="w-7 h-7 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-green-700">车辆审核</span>
              </button>

              <button @click="$router.push('/admin/violations')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-red-200 hover:bg-red-50/50 transition-all group">
                <div class="w-14 h-14 bg-red-100 rounded-2xl flex items-center justify-center group-hover:bg-red-200 transition-colors">
                  <svg class="w-7 h-7 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-red-700">违规处理</span>
              </button>

              <button @click="$router.push('/admin/notifications')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-amber-200 hover:bg-amber-50/50 transition-all group">
                <div class="w-14 h-14 bg-amber-100 rounded-2xl flex items-center justify-center group-hover:bg-amber-200 transition-colors">
                  <svg class="w-7 h-7 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M11 5.882V19.24a1.76 1.76 0 01-3.417.592l-2.147-6.15M18 13a3 3 0 100-6M5.436 13.683A4.001 4.001 0 017 6h1.832c4.1 0 7.625-1.234 9.168-3v14c-1.543-1.766-5.067-3-9.168-3H7a3.988 3.988 0 01-1.564-.317z"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-amber-700">通知发布</span>
              </button>

              <button @click="$router.push('/admin/stats')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-teal-200 hover:bg-teal-50/50 transition-all group">
                <div class="w-14 h-14 bg-teal-100 rounded-2xl flex items-center justify-center group-hover:bg-teal-200 transition-colors">
                  <svg class="w-7 h-7 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-teal-700">数据统计</span>
              </button>

              <button @click="$router.push('/admin/settings')" class="flex flex-col items-center gap-3 p-5 rounded-xl border border-gray-100 hover:border-purple-200 hover:bg-purple-50/50 transition-all group">
                <div class="w-14 h-14 bg-purple-100 rounded-2xl flex items-center justify-center group-hover:bg-purple-200 transition-colors">
                  <svg class="w-7 h-7 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                  </svg>
                </div>
                <span class="text-sm font-medium text-gray-700 group-hover:text-purple-700">系统设置</span>
              </button>
            </div>
          </div>

          <!-- Pending reviews -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-lg font-semibold text-gray-800">待审核登记</h2>
              <button @click="$router.push('/admin/pending')" class="text-xs text-indigo-600 hover:text-indigo-700 font-medium">
                查看全部 &rarr;
              </button>
            </div>
            <div v-if="pendingCount === 0" class="text-center py-8 text-gray-400 text-sm">
              暂无待审核记录
            </div>
            <div v-else class="flex flex-col items-center gap-4 py-4">
              <div class="w-16 h-16 bg-amber-50 rounded-2xl flex items-center justify-center">
                <svg class="w-8 h-8 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
              </div>
              <p class="text-gray-700 font-medium">{{ pendingCount }} 条待审核登记</p>
              <button
                @click="$router.push('/admin/pending')"
                class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors"
              >
                前往审核
              </button>
            </div>
          </div>

          <!-- Approved vehicles quick link -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-lg font-semibold text-gray-800">已通过车辆</h2>
              <button @click="$router.push('/admin/approved')" class="text-xs text-indigo-600 hover:text-indigo-700 font-medium">
                查看全部 &rarr;
              </button>
            </div>
            <div class="flex flex-col items-center gap-4 py-4">
              <div class="w-16 h-16 bg-green-50 rounded-2xl flex items-center justify-center">
                <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
              </div>
              <p class="text-gray-700 font-medium">{{ approvedCount }} 辆已通过</p>
              <button
                @click="$router.push('/admin/approved')"
                class="px-4 py-2 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 transition-colors"
              >
                搜索与导出
              </button>
            </div>
          </div>
        </div>

        <!-- Sidebar -->
        <div class="space-y-6">
          <!-- Recent violations -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <div class="flex items-center justify-between mb-4">
              <h2 class="text-lg font-semibold text-gray-800">近期违规</h2>
              <button @click="$router.push('/admin/violations')" class="text-xs text-indigo-600 hover:text-indigo-700 font-medium">查看全部 &rarr;</button>
            </div>
            <div v-if="recentViolations.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无违规记录</div>
            <div v-else class="space-y-3">
              <div v-for="v in recentViolations" :key="v.id" class="p-3 border rounded-lg"
                :class="v.severity === '严重' ? 'border-red-100 bg-red-50/30' : 'border-amber-100 bg-amber-50/30'">
                <div class="flex justify-between items-start">
                  <p class="text-sm text-gray-700 font-medium">{{ v.violation_type }}</p>
                  <span class="text-xs px-1.5 py-0.5 rounded"
                    :class="v.severity === '严重' ? 'text-red-600 bg-red-100' : 'text-amber-600 bg-amber-100'">{{ v.severity }}</span>
                </div>
                <p class="text-xs text-gray-500 mt-1">{{ v.owner_id }} · {{ v.plate_number }} · {{ v.location }}</p>
                <p class="text-xs text-gray-400 mt-1">{{ new Date(v.created_at).toLocaleString('zh-CN') }}</p>
              </div>
            </div>
          </div>

          <!-- System status -->
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h2 class="text-lg font-semibold text-gray-800 mb-4">系统状态</h2>
            <div class="space-y-3">
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">系统运行</span>
                <span class="flex items-center gap-1.5 text-sm text-green-600">
                  <span class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
                  正常
                </span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">今日活跃用户</span>
                <span class="text-sm text-gray-800 font-medium">42</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-sm text-gray-600">数据库容量</span>
                <span class="text-sm text-gray-800 font-medium">2.4 MB</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { getPendingVehicles, getApprovedVehicles } from '../api/vehicle'
import { getUsers } from '../api/user'
import { getViolationsAdmin } from '../api/violation'

const router = useRouter()
const authStore = useAuthStore()

const pendingCount = ref(0)
const approvedCount = ref(0)
const userCount = ref(0)
const violationCount = ref(0)
const recentViolations = ref([])

async function loadStats() {
  try {
    const [pendingRes, approvedRes, userRes, violationRes] = await Promise.all([
      getPendingVehicles({ page: 1, page_size: 1 }),
      getApprovedVehicles({ page: 1, page_size: 1 }),
      getUsers({ page: 1, page_size: 1 }),
      getViolationsAdmin({ page: 1, page_size: 5 }),
    ])
    pendingCount.value = pendingRes.data.total
    approvedCount.value = approvedRes.data.total
    userCount.value = userRes.data.total
    violationCount.value = violationRes.data.total
    recentViolations.value = violationRes.data.violations
  } catch (e) {
    console.error('加载统计数据失败', e)
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

onMounted(loadStats)
</script>
