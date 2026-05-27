import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { guest: true },
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { requiresAuth: true, role: 'driver' },
  },
  {
    path: '/vehicle/register',
    name: 'VehicleRegister',
    component: () => import('../views/VehicleRegister.vue'),
    meta: { requiresAuth: true, role: 'driver' },
  },
  {
    path: '/vehicles',
    name: 'MyVehicles',
    component: () => import('../views/MyVehicles.vue'),
    meta: { requiresAuth: true, role: 'driver' },
  },
  {
    path: '/admin',
    name: 'AdminPanel',
    component: () => import('../views/AdminPanel.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: () => import('../views/UserManagement.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/pending',
    name: 'PendingReview',
    component: () => import('../views/PendingReview.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/approved',
    name: 'ApprovedVehicles',
    component: () => import('../views/ApprovedVehicles.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/violations',
    name: 'ViolationManagement',
    component: () => import('../views/ViolationManagement.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/notifications',
    name: 'NotificationManagement',
    component: () => import('../views/NotificationManagement.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/stats',
    name: 'DataStats',
    component: () => import('../views/DataStats.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/settings',
    name: 'AdminSettings',
    component: () => import('../views/AdminSettings.vue'),
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('../views/Notifications.vue'),
    meta: { requiresAuth: true, role: 'driver' },
  },
  {
    path: '/violations',
    name: 'MyViolations',
    component: () => import('../views/MyViolations.vue'),
    meta: { requiresAuth: true, role: 'driver' },
  },
  {
    path: '/',
    redirect: '/login',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!authStore.isLoggedIn) {
      return next('/login')
    }
    if (!authStore.user) {
      try {
        await authStore.fetchUser()
      } catch {
        authStore.logout()
        return next('/login')
      }
    }
    if (to.meta.role && authStore.userRole !== to.meta.role) {
      return next(authStore.userRole === 'admin' ? '/admin' : '/dashboard')
    }
  }

  if (to.meta.guest && authStore.isLoggedIn) {
    if (!authStore.user) {
      try {
        await authStore.fetchUser()
      } catch {
        authStore.logout()
        return next()
      }
    }
    return next(authStore.userRole === 'admin' ? '/admin' : '/dashboard')
  }

  next()
})

export default router
