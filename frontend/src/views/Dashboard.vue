<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Top navigation -->
    <nav class="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 bg-blue-600 rounded-xl flex items-center justify-center">
              <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 10V3L4 14h7v7l9-11h-7z"/>
              </svg>
            </div>
            <span class="text-lg font-bold text-gray-800">校园电动车管理</span>
          </div>
          <div class="flex items-center gap-4">
            <div class="flex items-center gap-2 px-3 py-1.5 bg-green-50 rounded-lg">
              <div class="w-2 h-2 bg-green-500 rounded-full"></div>
              <span class="text-sm text-green-700">{{ authStore.user?.nickname || authStore.user?.username }}</span>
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
      <!-- Welcome banner -->
      <div class="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-2xl p-6 sm:p-8 mb-8 text-white relative overflow-hidden">
        <div class="absolute top-0 right-0 w-64 h-64 bg-white/5 rounded-full -translate-y-1/2 translate-x-1/4"></div>
        <div class="absolute bottom-0 left-1/2 w-48 h-48 bg-white/5 rounded-full translate-y-1/2"></div>
        <div class="relative z-10">
          <h1 class="text-2xl sm:text-3xl font-bold mb-2">你好，{{ authStore.user?.nickname || authStore.user?.username }}！</h1>
          <p class="text-blue-100">欢迎使用校园电动车管理系统，祝您安全出行。</p>
        </div>
      </div>

      <!-- Quick stats -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow">
          <div class="flex items-center justify-between mb-3">
            <div class="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/>
              </svg>
            </div>
            <span class="text-xs text-gray-400">我的车辆</span>
          </div>
          <p class="text-2xl font-bold text-gray-800">{{ vehicleCount }}</p>
          <p class="text-xs text-gray-500 mt-1">已登记车辆数</p>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow">
          <div class="flex items-center justify-between mb-3">
            <div class="w-10 h-10 bg-green-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
              </svg>
            </div>
            <span class="text-xs text-gray-400">通行状态</span>
          </div>
          <p class="text-2xl font-bold" :class="violationCount > 0 ? 'text-amber-600' : 'text-green-600'">{{ violationCount > 0 ? '需注意' : '正常' }}</p>
          <p class="text-xs text-gray-500 mt-1">校园通行权限</p>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow cursor-pointer" @click="$router.push('/violations')">
          <div class="flex items-center justify-between mb-3">
            <div class="w-10 h-10 bg-amber-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"/>
              </svg>
            </div>
            <span class="text-xs text-gray-400">违规记录</span>
          </div>
          <p class="text-2xl font-bold text-gray-800">{{ violationCount }}</p>
          <p class="text-xs text-gray-500 mt-1">违规次数</p>
        </div>

        <div class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow cursor-pointer" @click="$router.push('/notifications')">
          <div class="flex items-center justify-between mb-3">
            <div class="w-10 h-10 bg-purple-50 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"/>
              </svg>
            </div>
            <span class="text-xs text-gray-400">系统通知</span>
          </div>
          <p class="text-2xl font-bold text-gray-800">{{ unreadCount }}</p>
          <p class="text-xs text-gray-500 mt-1">未读通知</p>
        </div>
      </div>

      <!-- Content grid -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <!-- Quick actions -->
        <div class="lg:col-span-2">
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h2 class="text-lg font-semibold text-gray-800 mb-4">快捷操作</h2>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <button @click="$router.push('/vehicle/register')" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-blue-200 hover:bg-blue-50 transition-all group">
                <div class="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center group-hover:bg-blue-200 transition-colors">
                  <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 4v16m8-8H4"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-blue-700">登记车辆</span>
              </button>
              <button @click="$router.push('/vehicles')" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-green-200 hover:bg-green-50 transition-all group">
                <div class="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center group-hover:bg-green-200 transition-colors">
                  <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-green-700">我的登记</span>
              </button>
              <button @click="showRidingRules = true" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-amber-200 hover:bg-amber-50 transition-all group">
                <div class="w-12 h-12 bg-amber-100 rounded-xl flex items-center justify-center group-hover:bg-amber-200 transition-colors">
                  <svg class="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-amber-700">骑行规范</span>
              </button>
              <button @click="showParkingZones = true" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-purple-200 hover:bg-purple-50 transition-all group">
                <div class="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center group-hover:bg-purple-200 transition-colors">
                  <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-purple-700">停放区域</span>
              </button>
              <button @click="$router.push('/violations')" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-red-200 hover:bg-red-50 transition-all group">
                <div class="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center group-hover:bg-red-200 transition-colors">
                  <svg class="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-red-700">违规记录</span>
              </button>
              <button @click="showHelpCenter = true" class="flex flex-col items-center gap-2 p-4 rounded-xl border border-gray-100 hover:border-teal-200 hover:bg-teal-50 transition-all group">
                <div class="w-12 h-12 bg-teal-100 rounded-xl flex items-center justify-center group-hover:bg-teal-200 transition-colors">
                  <svg class="w-6 h-6 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                  </svg>
                </div>
                <span class="text-sm text-gray-600 group-hover:text-teal-700">帮助中心</span>
              </button>
            </div>
          </div>
        </div>

        <!-- Notices -->
        <div>
          <div class="bg-white rounded-xl border border-gray-100 p-6">
            <h2 class="text-lg font-semibold text-gray-800 mb-4">最新通知</h2>
            <div v-if="notifications.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无通知</div>
            <div v-else class="space-y-3">
              <div v-for="n in notifications" :key="n.id" @click="openNotification(n)"
                class="flex gap-3 p-3 rounded-lg cursor-pointer transition-colors"
                :class="n.is_read ? 'hover:bg-gray-50' : 'bg-blue-50/50 hover:bg-blue-50'">
                <div class="w-2 h-2 rounded-full mt-2 flex-shrink-0" :class="n.is_read ? 'bg-gray-300' : 'bg-blue-500'"></div>
                <div>
                  <p class="text-sm text-gray-700" :class="{ 'font-medium': !n.is_read }">{{ n.title }}</p>
                  <p class="text-xs text-gray-400 mt-1">{{ new Date(n.created_at).toLocaleDateString('zh-CN') }}</p>
                </div>
              </div>
            </div>
            <button @click="$router.push('/notifications')" class="w-full mt-4 text-center text-sm text-blue-600 hover:text-blue-700 py-2 rounded-lg hover:bg-blue-50 transition-colors">
              查看全部通知
            </button>
          </div>
        </div>
      </div>

      <!-- Notification detail modal -->
      <div v-if="selectedNotification" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="selectedNotification = null">
        <div class="bg-white rounded-xl max-w-lg w-full p-6 max-h-[80vh] overflow-y-auto">
          <h2 class="text-lg font-bold text-gray-800">{{ selectedNotification.title }}</h2>
          <p class="text-xs text-gray-400 mt-1">{{ new Date(selectedNotification.created_at).toLocaleString('zh-CN') }}</p>
          <div class="mt-4 text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">{{ selectedNotification.content }}</div>
          <div class="mt-6 flex justify-end">
            <button @click="selectedNotification = null" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">关闭</button>
          </div>
        </div>
      </div>
      <!-- Riding rules modal -->
      <div v-if="showRidingRules" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="showRidingRules = false">
        <div class="bg-white rounded-xl max-w-lg w-full p-6 max-h-[85vh] overflow-y-auto">
          <div class="flex items-center gap-3 mb-5">
            <div class="w-10 h-10 bg-amber-100 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/>
              </svg>
            </div>
            <h2 class="text-lg font-bold text-gray-800">校园骑行规范</h2>
          </div>
          <div class="space-y-4">
            <div class="p-4 bg-red-50 border border-red-100 rounded-lg">
              <h3 class="text-sm font-semibold text-red-700 mb-2">限速要求</h3>
              <p class="text-sm text-red-600">校园内电动车限速 15km/h，教学区域限速 10km/h。严禁超速行驶。</p>
            </div>
            <div class="p-4 bg-blue-50 border border-blue-100 rounded-lg">
              <h3 class="text-sm font-semibold text-blue-700 mb-2">佩戴头盔</h3>
              <p class="text-sm text-blue-600">骑行电动车必须佩戴安全头盔，未佩戴头盔将被记录违规。</p>
            </div>
            <div class="p-4 bg-amber-50 border border-amber-100 rounded-lg">
              <h3 class="text-sm font-semibold text-amber-700 mb-2">禁止载人</h3>
              <p class="text-sm text-amber-600">校园内电动车严禁搭载他人，仅限驾驶人单人骑行。</p>
            </div>
            <div class="p-4 bg-purple-50 border border-purple-100 rounded-lg">
              <h3 class="text-sm font-semibold text-purple-700 mb-2">规范停放</h3>
              <p class="text-sm text-purple-600">电动车必须停放在指定停放区域内，不得占用人行道、消防通道及建筑出入口。</p>
            </div>
            <div class="p-4 bg-green-50 border border-green-100 rounded-lg">
              <h3 class="text-sm font-semibold text-green-700 mb-2">禁行区域</h3>
              <p class="text-sm text-green-600">教学楼前广场、图书馆周边步行区、体育场内部为电动车禁行区域。</p>
            </div>
            <div class="p-4 bg-teal-50 border border-teal-100 rounded-lg">
              <h3 class="text-sm font-semibold text-teal-700 mb-2">充电安全</h3>
              <p class="text-sm text-teal-600">严禁在宿舍、教学楼内充电。请使用校园指定充电桩，禁止私拉电线充电。</p>
            </div>
            <div class="p-4 bg-gray-50 border border-gray-100 rounded-lg">
              <h3 class="text-sm font-semibold text-gray-700 mb-2">夜间骑行</h3>
              <p class="text-sm text-gray-600">夜间骑行必须开启车灯，保持低速慢行，注意避让行人。</p>
            </div>
          </div>
          <div class="mt-6 flex justify-end">
            <button @click="showRidingRules = false" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">关闭</button>
          </div>
        </div>
      </div>

      <!-- Help center modal -->
      <div v-if="showHelpCenter" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="showHelpCenter = false">
        <div class="bg-white rounded-xl max-w-lg w-full p-6 max-h-[85vh] overflow-y-auto">
          <div class="flex items-center gap-3 mb-5">
            <div class="w-10 h-10 bg-teal-100 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
            </div>
            <h2 class="text-lg font-bold text-gray-800">帮助中心</h2>
          </div>
          <div class="space-y-3">
            <div v-for="(item, index) in helpItems" :key="index" class="border border-gray-100 rounded-lg overflow-hidden">
              <button @click="toggleHelp(index)" class="w-full flex items-center justify-between p-4 text-left hover:bg-gray-50 transition-colors">
                <span class="text-sm font-medium text-gray-700">{{ item.question }}</span>
                <svg class="w-4 h-4 text-gray-400 transition-transform" :class="{ 'rotate-180': expandedHelp === index }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
                </svg>
              </button>
              <div v-if="expandedHelp === index" class="px-4 pb-4 text-sm text-gray-600 leading-relaxed border-t border-gray-50 pt-3">
                {{ item.answer }}
              </div>
            </div>
          </div>
          <div class="mt-6 flex justify-end">
            <button @click="showHelpCenter = false" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">关闭</button>
          </div>
        </div>
      </div>

      <!-- Parking zones modal -->
      <div v-if="showParkingZones" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="showParkingZones = false">
        <div class="bg-white rounded-xl max-w-lg w-full p-6 max-h-[85vh] overflow-y-auto">
          <div class="flex items-center gap-3 mb-5">
            <div class="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
              <svg class="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/>
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/>
              </svg>
            </div>
            <h2 class="text-lg font-bold text-gray-800">停放区域</h2>
          </div>
          <div v-if="parkingZones.length === 0" class="text-center py-8 text-gray-400 text-sm">
            暂无停放区域信息
          </div>
          <div v-else class="space-y-3">
            <div v-for="zone in parkingZones" :key="zone.id" class="p-4 border border-gray-100 rounded-lg hover:border-purple-100 hover:bg-purple-50/30 transition-colors">
              <div class="flex items-start justify-between">
                <div>
                  <h3 class="text-sm font-semibold text-gray-800">{{ zone.name }}</h3>
                  <p class="text-xs text-gray-500 mt-1">{{ zone.location }}</p>
                </div>
                <span class="text-xs px-2 py-0.5 rounded-full" :class="zone.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">
                  {{ zone.is_active ? '开放中' : '已关闭' }}
                </span>
              </div>
              <div class="mt-2 flex flex-wrap gap-3 text-xs text-gray-500">
                <span v-if="zone.capacity">容量：{{ zone.capacity }} 辆</span>
                <span v-if="zone.open_time">开放时间：{{ zone.open_time }}</span>
              </div>
              <p v-if="zone.description" class="mt-2 text-xs text-gray-500">{{ zone.description }}</p>
            </div>
          </div>
          <div class="mt-6 flex justify-end">
            <button @click="showParkingZones = false" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">关闭</button>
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
import { getMyVehicles } from '../api/vehicle'
import { getMyViolations } from '../api/violation'
import { getNotificationsUser, getUnreadCount, markAsRead } from '../api/notification'
import { getParkingZones } from '../api/parking'

const router = useRouter()
const authStore = useAuthStore()

const vehicleCount = ref(0)
const violationCount = ref(0)
const unreadCount = ref(0)
const notifications = ref([])
const selectedNotification = ref(null)

const showRidingRules = ref(false)
const showHelpCenter = ref(false)
const showParkingZones = ref(false)
const parkingZones = ref([])
const expandedHelp = ref(null)

const helpItems = [
  { question: '如何登记我的电动车？', answer: '点击首页"登记车辆"按钮，填写车辆信息（车牌号、车辆类型、电池类型）并上传车辆照片，提交后等待管理员审核通过即可。' },
  { question: '登记审核需要多长时间？', answer: '一般情况下，管理员会在1-3个工作日内完成审核。您可以在"我的登记"页面查看审核状态。如被退回，请根据退回原因修改后重新提交。' },
  { question: '如何查看我的违规记录？', answer: '点击首页"违规记录"按钮或顶部统计卡片中的违规记录区域，即可查看所有违规详情，包括违规类型、地点、时间和严重程度。' },
  { question: '收到违规通知怎么办？', answer: '请及时查看违规详情，了解违规原因。轻微违规注意改正即可；多次违规或严重违规可能影响校园通行权限，请务必遵守骑行规范。' },
  { question: '在哪里可以停放电动车？', answer: '请点击首页"停放区域"查看所有允许停放的区域列表。请务必将车辆停放在指定区域内，否则将被记录为违规停放。' },
  { question: '如何修改个人信息？', answer: '目前个人信息由管理员统一管理。如需修改姓名、学号等信息，请联系校园管理处或系统管理员。' },
  { question: '系统通知在哪里查看？', answer: '点击首页右侧"最新通知"区域可查看近期通知，点击"查看全部通知"可查看历史所有通知。未读通知会以蓝色圆点标记。' },
  { question: '忘记密码怎么办？', answer: '请联系系统管理员重置密码。管理员联系方式可咨询校园保卫处或学生服务中心。' },
]

function toggleHelp(index) {
  expandedHelp.value = expandedHelp.value === index ? null : index
}

async function loadData() {
  try {
    const [vehicleRes, violationRes, unreadRes, notifRes] = await Promise.all([
      getMyVehicles(),
      getMyViolations({ page: 1, page_size: 1 }),
      getUnreadCount(),
      getNotificationsUser({ page: 1, page_size: 5 }),
    ])
    vehicleCount.value = vehicleRes.data.total
    violationCount.value = violationRes.data.total
    unreadCount.value = unreadRes.data.count
    notifications.value = notifRes.data.notifications
  } catch (e) {
    console.error(e)
  }
}

async function loadParkingZones() {
  try {
    const res = await getParkingZones()
    parkingZones.value = res.data.zones
  } catch (e) {
    console.error(e)
  }
}

async function openNotification(n) {
  selectedNotification.value = n
  if (!n.is_read) {
    try {
      await markAsRead(n.id)
      n.is_read = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    } catch (e) {
      console.error(e)
    }
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

onMounted(() => {
  loadData()
  loadParkingZones()
})
</script>
