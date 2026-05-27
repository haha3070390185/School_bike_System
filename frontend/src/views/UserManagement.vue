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
            <span class="text-lg font-bold text-gray-800">用户管理</span>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Toolbar -->
      <div class="bg-white rounded-xl border border-gray-100 p-5 mb-6">
        <div class="flex flex-wrap items-end gap-4">
          <div class="flex-1 min-w-[180px]">
            <label class="block text-sm text-gray-600 mb-1">搜索</label>
            <input
              v-model="keyword"
              type="text"
              placeholder="学号/工号或姓名"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              @keyup.enter="handleSearch"
            />
          </div>
          <div class="min-w-[120px]">
            <label class="block text-sm text-gray-600 mb-1">角色</label>
            <select
              v-model="roleFilter"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            >
              <option value="">全部</option>
              <option value="driver">普通用户</option>
              <option value="admin">管理员</option>
            </select>
          </div>
          <div class="flex gap-2">
            <button @click="handleSearch" class="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 transition-colors">
              搜索
            </button>
            <button @click="handleReset" class="px-4 py-2 bg-gray-100 text-gray-600 text-sm rounded-lg hover:bg-gray-200 transition-colors">
              重置
            </button>
          </div>
          <div class="flex gap-2 ml-auto">
            <button @click="openCreateModal" class="px-4 py-2 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 transition-colors">
              添加用户
            </button>
            <button @click="triggerImport" class="px-4 py-2 bg-amber-600 text-white text-sm rounded-lg hover:bg-amber-700 transition-colors">
              Excel导入
            </button>
            <input ref="fileInput" type="file" accept=".xlsx,.xls" class="hidden" @change="handleFileChange" />
          </div>
        </div>
      </div>

      <!-- Table -->
      <div class="bg-white rounded-xl border border-gray-100 overflow-hidden">
        <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
          <h2 class="text-base font-semibold text-gray-800">用户列表</h2>
          <span class="text-xs bg-indigo-100 text-indigo-700 px-2.5 py-1 rounded-full font-medium">共 {{ total }} 人</span>
        </div>

        <div v-if="loading" class="flex items-center justify-center py-20">
          <div class="w-8 h-8 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></div>
        </div>

        <div v-else-if="users.length === 0" class="flex flex-col items-center justify-center py-20 text-gray-400">
          <svg class="w-16 h-16 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z"/>
          </svg>
          <p>暂无用户数据</p>
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="text-left py-3 px-4 text-gray-500 font-medium">学号/工号</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">姓名</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">昵称</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">角色</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">状态</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">注册时间</th>
                <th class="text-left py-3 px-4 text-gray-500 font-medium">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in users" :key="u.id" class="border-b border-gray-50 hover:bg-gray-50/50 transition-colors">
                <td class="py-3 px-4 text-gray-700 font-medium">{{ u.user_id }}</td>
                <td class="py-3 px-4 text-gray-700">{{ u.username }}</td>
                <td class="py-3 px-4 text-gray-500">{{ u.nickname || '-' }}</td>
                <td class="py-3 px-4">
                  <span v-if="u.role === 'admin'" class="px-2 py-0.5 bg-purple-50 text-purple-700 rounded text-xs font-medium">管理员</span>
                  <span v-else class="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs">普通用户</span>
                </td>
                <td class="py-3 px-4">
                  <span v-if="u.is_active" class="text-green-600 text-xs font-medium">正常</span>
                  <span v-else class="text-red-600 text-xs font-medium">已禁用</span>
                </td>
                <td class="py-3 px-4 text-gray-500">{{ formatDate(u.created_at) }}</td>
                <td class="py-3 px-4">
                  <div class="flex gap-2">
                    <button @click="openEditModal(u)" class="px-3 py-1 bg-blue-50 text-blue-700 text-xs font-medium rounded-md hover:bg-blue-100 transition-colors">
                      编辑
                    </button>
                    <button
                      v-if="u.role !== 'admin'"
                      @click="handleDelete(u)"
                      class="px-3 py-1 bg-red-50 text-red-600 text-xs font-medium rounded-md hover:bg-red-100 transition-colors"
                    >
                      删除
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="px-6 py-4 border-t border-gray-100 flex items-center justify-between">
          <p class="text-sm text-gray-500">第 {{ page }} / {{ totalPages }} 页，共 {{ total }} 条</p>
          <div class="flex items-center gap-2">
            <button @click="goPage(page - 1)" :disabled="page <= 1" class="px-3 py-1.5 text-sm border border-gray-200 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors">
              上一页
            </button>
            <button @click="goPage(page + 1)" :disabled="page >= totalPages" class="px-3 py-1.5 text-sm border border-gray-200 rounded-md hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors">
              下一页
            </button>
          </div>
        </div>
      </div>
    </main>

    <!-- Create/Edit User Modal -->
    <div v-if="showModal" class="fixed inset-0 z-[100] flex items-center justify-center">
      <div class="absolute inset-0 bg-black/40" @click="closeModal"></div>
      <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-md mx-4 p-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-4">{{ isEdit ? '编辑用户' : '添加用户' }}</h3>
        <div class="space-y-4">
          <div>
            <label class="block text-sm text-gray-600 mb-1">学号/工号</label>
            <input
              v-model="form.user_id"
              type="text"
              :disabled="isEdit"
              placeholder="请输入学号/工号"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
          </div>
          <div>
            <label class="block text-sm text-gray-600 mb-1">姓名</label>
            <input
              v-model="form.username"
              type="text"
              placeholder="请输入姓名"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div>
            <label class="block text-sm text-gray-600 mb-1">昵称</label>
            <input
              v-model="form.nickname"
              type="text"
              placeholder="请输入昵称（可选）"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div>
            <label class="block text-sm text-gray-600 mb-1">{{ isEdit ? '新密码（留空不修改）' : '密码' }}</label>
            <input
              v-model="form.password"
              type="password"
              :placeholder="isEdit ? '留空则不修改密码' : '请输入密码'"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
          <div>
            <label class="block text-sm text-gray-600 mb-1">角色</label>
            <select
              v-model="form.role"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            >
              <option value="driver">普通用户</option>
              <option value="admin">管理员</option>
            </select>
          </div>
          <div v-if="isEdit">
            <label class="block text-sm text-gray-600 mb-1">状态</label>
            <select
              v-model="form.is_active"
              class="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            >
              <option :value="true">正常</option>
              <option :value="false">禁用</option>
            </select>
          </div>
        </div>
        <div class="flex justify-end gap-3 mt-6">
          <button @click="closeModal" class="px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors">
            取消
          </button>
          <button @click="handleSubmit" :disabled="submitting" class="px-4 py-2 text-sm text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors">
            {{ submitting ? '提交中...' : '确认' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Import Result Modal -->
    <div v-if="showImportResult" class="fixed inset-0 z-[100] flex items-center justify-center">
      <div class="absolute inset-0 bg-black/40" @click="showImportResult = false"></div>
      <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-md mx-4 p-6">
        <h3 class="text-lg font-semibold text-gray-800 mb-4">导入结果</h3>
        <div class="space-y-3">
          <div class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
            <span class="text-sm text-gray-600">总记录数</span>
            <span class="text-sm font-medium text-gray-800">{{ importResult.total }}</span>
          </div>
          <div class="flex items-center justify-between p-3 bg-green-50 rounded-lg">
            <span class="text-sm text-green-700">成功导入</span>
            <span class="text-sm font-medium text-green-700">{{ importResult.success }}</span>
          </div>
          <div v-if="importResult.failed > 0" class="flex items-center justify-between p-3 bg-red-50 rounded-lg">
            <span class="text-sm text-red-700">导入失败</span>
            <span class="text-sm font-medium text-red-700">{{ importResult.failed }}</span>
          </div>
          <div v-if="importResult.errors.length > 0" class="mt-3">
            <p class="text-sm text-gray-600 mb-2">错误详情：</p>
            <div class="max-h-40 overflow-y-auto bg-gray-50 rounded-lg p-3 space-y-1">
              <p v-for="(err, i) in importResult.errors" :key="i" class="text-xs text-red-600">{{ err }}</p>
            </div>
          </div>
        </div>
        <div class="flex justify-end mt-5">
          <button @click="showImportResult = false" class="px-4 py-2 text-sm text-white bg-indigo-600 rounded-lg hover:bg-indigo-700 transition-colors">
            确定
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getUsers, createUser, updateUser, deleteUser, importUsers } from '../api/user'

const users = ref([])
const loading = ref(false)
const submitting = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const totalPages = ref(0)
const keyword = ref('')
const roleFilter = ref('')

const showModal = ref(false)
const isEdit = ref(false)
const editingUserId = ref('')
const form = reactive({
  user_id: '',
  username: '',
  nickname: '',
  password: '',
  role: 'driver',
  is_active: true,
})

const fileInput = ref(null)
const showImportResult = ref(false)
const importResult = reactive({ total: 0, success: 0, failed: 0, errors: [] })

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' })
}

async function fetchList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    if (roleFilter.value) params.role = roleFilter.value

    const res = await getUsers(params)
    users.value = res.data.users
    total.value = res.data.total
    totalPages.value = res.data.total_pages
  } catch (e) {
    console.error('加载用户列表失败', e)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchList()
}

function handleReset() {
  keyword.value = ''
  roleFilter.value = ''
  page.value = 1
  fetchList()
}

function goPage(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  fetchList()
}

function openCreateModal() {
  isEdit.value = false
  editingUserId.value = ''
  form.user_id = ''
  form.username = ''
  form.nickname = ''
  form.password = ''
  form.role = 'driver'
  form.is_active = true
  showModal.value = true
}

function openEditModal(user) {
  isEdit.value = true
  editingUserId.value = user.user_id
  form.user_id = user.user_id
  form.username = user.username
  form.nickname = user.nickname || ''
  form.password = ''
  form.role = user.role
  form.is_active = user.is_active
  showModal.value = true
}

function closeModal() {
  showModal.value = false
}

async function handleSubmit() {
  if (!form.user_id.trim() || !form.username.trim()) {
    alert('学号/工号和姓名不能为空')
    return
  }
  if (!isEdit.value && !form.password.trim()) {
    alert('请输入密码')
    return
  }

  submitting.value = true
  try {
    if (isEdit.value) {
      const payload = {
        username: form.username,
        nickname: form.nickname || null,
        role: form.role,
        is_active: form.is_active,
      }
      if (form.password.trim()) {
        payload.password = form.password
      }
      await updateUser(editingUserId.value, payload)
    } else {
      await createUser({
        user_id: form.user_id,
        username: form.username,
        nickname: form.nickname || null,
        password: form.password,
        role: form.role,
      })
    }
    closeModal()
    fetchList()
  } catch (e) {
    alert('操作失败：' + (e.response?.data?.detail || '未知错误'))
  } finally {
    submitting.value = false
  }
}

async function handleDelete(user) {
  if (!confirm(`确认删除用户 ${user.username}（${user.user_id}）？此操作不可恢复。`)) return
  try {
    await deleteUser(user.user_id)
    fetchList()
  } catch (e) {
    alert('删除失败：' + (e.response?.data?.detail || '未知错误'))
  }
}

function triggerImport() {
  fileInput.value.click()
}

async function handleFileChange(event) {
  const file = event.target.files[0]
  if (!file) return
  event.target.value = ''

  loading.value = true
  try {
    const res = await importUsers(file)
    importResult.total = res.data.total
    importResult.success = res.data.success
    importResult.failed = res.data.failed
    importResult.errors = res.data.errors || []
    showImportResult.value = true
    fetchList()
  } catch (e) {
    alert('导入失败：' + (e.response?.data?.detail || '未知错误'))
  } finally {
    loading.value = false
  }
}

onMounted(fetchList)
</script>
