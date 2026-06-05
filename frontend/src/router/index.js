import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/login',     name: 'Login',     component: () => import('../views/LoginView.vue'), meta: { public: true } },
  { path: '/',          redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: () => import('../views/DashboardView.vue') },
  { path: '/clients',   name: 'Clients',   component: () => import('../views/ClientsView.vue') },
  { path: '/clients/new', name: 'NewClient', component: () => import('../views/NewClientView.vue') },
  { path: '/clients/:id', name: 'ClientDetail', component: () => import('../views/ClientDetailView.vue') },
  { path: '/sales',     name: 'Sales',     component: () => import('../views/SalesView.vue') },
  { path: '/stock',     name: 'Stock',     component: () => import('../views/StockView.vue') },
  { path: '/reports',   name: 'Reports',   component: () => import('../views/ReportsView.vue') },
  { path: '/settings',  name: 'Settings',  component: () => import('../views/SettingsView.vue') },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isLoggedIn) return '/login'
  if (to.path === '/login' && auth.isLoggedIn) return '/dashboard'
})

export default router
