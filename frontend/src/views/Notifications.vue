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
            <span class="text-lg font-bold text-gray-800">系统通知</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div v-if="notifications.length === 0" class="text-center py-20 text-gray-400 text-sm">暂无通知</div>
      <div v-else class="space-y-3">
        <div v-for="n in notifications" :key="n.id"
          @click="openNotification(n)"
          class="bg-white rounded-xl border border-gray-100 p-5 hover:shadow-md transition-shadow cursor-pointer">
          <div class="flex items-start gap-3">
            <div class="w-2 h-2 rounded-full mt-2 flex-shrink-0" :class="n.is_read ? 'bg-gray-300' : 'bg-blue-500'"></div>
            <div class="flex-1">
              <h3 class="font-medium text-gray-800" :class="{ 'font-bold': !n.is_read }">{{ n.title }}</h3>
              <p class="text-sm text-gray-500 mt-1 line-clamp-2">{{ n.content }}</p>
              <p class="text-xs text-gray-400 mt-2">{{ formatDate(n.created_at) }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="totalPages > 1" class="flex items-center justify-center gap-2 mt-6">
        <button @click="goPage(page - 1)" :disabled="page <= 1" class="px-3 py-1 rounded border text-sm disabled:opacity-50">上一页</button>
        <span class="text-sm text-gray-600">{{ page }} / {{ totalPages }}</span>
        <button @click="goPage(page + 1)" :disabled="page >= totalPages" class="px-3 py-1 rounded border text-sm disabled:opacity-50">下一页</button>
      </div>

      <!-- Detail modal -->
      <div v-if="selectedNotification" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="selectedNotification = null">
        <div class="bg-white rounded-xl max-w-lg w-full p-6 max-h-[80vh] overflow-y-auto">
          <h2 class="text-lg font-bold text-gray-800">{{ selectedNotification.title }}</h2>
          <p class="text-xs text-gray-400 mt-1">{{ formatDate(selectedNotification.created_at) }}</p>
          <div class="mt-4 text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">{{ selectedNotification.content }}</div>
          <div class="mt-6 flex justify-end">
            <button @click="selectedNotification = null" class="px-4 py-2 bg-gray-100 text-gray-700 text-sm rounded-lg hover:bg-gray-200">关闭</button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getNotificationsUser, markAsRead } from '../api/notification'

const notifications = ref([])
const page = ref(1)
const totalPages = ref(1)
const selectedNotification = ref(null)

async function loadNotifications() {
  try {
    const res = await getNotificationsUser({ page: page.value, page_size: 20 })
    notifications.value = res.data.notifications
    totalPages.value = res.data.total_pages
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
    } catch (e) {
      console.error(e)
    }
  }
}

function goPage(p) {
  page.value = p
  loadNotifications()
}

function formatDate(dt) {
  return new Date(dt).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

onMounted(loadNotifications)
</script>
