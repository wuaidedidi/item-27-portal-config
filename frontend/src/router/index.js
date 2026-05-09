import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/login', component: () => import('../views/auth/LoginView.vue'), meta: { public: true } },
  { path: '/', component: () => import('../layouts/MainLayout.vue'), children: [
    { path: 'dashboard', component: () => import('../views/dashboard/DashboardView.vue'), meta: { title: '工作台' } },
    { path: 'portal/config', component: () => import('../views/portal/PortalConfigView.vue'), meta: { title: '门户配置', roles: ['system_admin', 'portal_configurator', 'content_editor'] } },
    { path: 'statistics', component: () => import('../views/statistics/StatisticsView.vue'), meta: { title: '访问统计', roles: ['system_admin', 'portal_configurator', 'content_editor'] } },
    { path: 'history', component: () => import('../views/history/HistoryView.vue'), meta: { title: '发布历史', roles: ['system_admin', 'portal_configurator', 'content_editor'] } },
    { path: 'users', component: () => import('../views/users/UsersView.vue'), meta: { title: '用户管理', roles: ['system_admin'] } },
    { path: 'profile', component: () => import('../views/profile/ProfileView.vue'), meta: { title: '个人中心' } },
  ] },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.token) return '/login'
  if (to.meta.public && auth.token) return '/dashboard'
  if (auth.token && !auth.user) {
    await auth.fetchMe()
  }
  const roles = to.meta.roles
  if (roles?.length && !roles.includes(auth.user?.role)) return '/dashboard'
  return true
})

export default router
