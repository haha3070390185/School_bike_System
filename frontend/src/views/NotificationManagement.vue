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
            <span class="text-lg font-bold text-gray-800">通知发布</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Publish form -->
      <div class="bg-white rounded-xl border border-gray-100 p-6 mb-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">发布新通知</h2>
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">通知标题</label>
            <input v-model="form.title" type="text" placeholder="请输入通知标题"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">通知内容</label>
            <textarea v-model="form.content" rows="5" placeholder="请输入通知内容，支持详细说明..."
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"></textarea>
          </div>
          <div class="flex justify-end">
            <button @click="submitNotification" :disabled="submitting"
              class="px-6 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 disabled:opacity-50">
              {{ submitting ? '发布中...' : '发布通知' }}
            </button>
          </div>
          <p v-if="submitMessage" class="text-sm" :class="submitSuccess ? 'text-green-600' : 'text-red-600'">{{ submitMessage }}</p>
        </div>
      </div>

      <!-- Notification list -->
      <div class="bg-white rounded-xl border border-gray-100 p-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">已发布通知</h2>
        <div v-if="notifications.length === 0" class="text-center py-8 text-gray-400 text-sm">暂无通知</div>
        <div v-else class="space-y-3">
          <div v-for="n in notifications" :key="n.id" class="p-4 border border-gray-100 rounded-lg hover:bg-gray-50">
            <div class="flex items-start justify-between">
              <div class="flex-1">
                <h3 class="font-medium text-gray-800">{{ n.title }}</h3>
                <p class="text-sm text-gray-500 mt-1 whitespace-pre-wrap">{{ n.content }}</p>
                <p class="text-xs text-gray-400 mt-2">{{ formatDate(n.created_at) }}</p>
              </div>
              <button @click="handleDelete(n.id)" class="text-red-400 hover:text-red-600 ml-4 flex-shrink-0">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                </svg>
              </button>
            </div>
          </div>
        </div>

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
import { createNotification, getNotificationsAdmin, deleteNotification } from '../api/notification'

const form = ref({ title: '', content: '' })
const submitting = ref(false)
const submitMessage = ref('')
const submitSuccess = ref(false)

const notifications = ref([])
const page = ref(1)
const totalPages = ref(1)

async function submitNotification() {
  if (!form.value.title.trim()) { submitMessage.value = '请输入标题'; submitSuccess.value = false; return }
  if (!form.value.content.trim()) { submitMessage.value = '请输入内容'; submitSuccess.value = false; return }

  submitting.value = true
  submitMessage.value = ''
  try {
    await createNotification(form.value)
    submitMessage.value = '通知已发布，将推送给所有用户'
    submitSuccess.value = true
    form.value = { title: '', content: '' }
    loadNotifications()
  } catch (e) {
    submitMessage.value = e.response?.data?.detail || '发布失败'
    submitSuccess.value = false
  } finally {
    submitting.value = false
  }
}

async function loadNotifications() {
  try {
    const res = await getNotificationsAdmin({ page: page.value, page_size: 10 })
    notifications.value = res.data.notifications
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error(e)
  }
}

async function handleDelete(id) {
  if (!confirm('确定删除此通知？删除后所有用户将无法再看到此通知。')) return
  try {
    await deleteNotification(id)
    loadNotifications()
  } catch (e) {
    alert(e.response?.data?.detail || '删除失败')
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
