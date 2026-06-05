<template>
  <div v-if="auth.isLoggedIn" style="display:flex;height:100vh;overflow:hidden">
    <!-- Sidebar -->
    <aside style="width:220px;background:#1a2847;display:flex;flex-direction:column;flex-shrink:0">
      <div style="padding:20px 18px 16px;border-bottom:1px solid rgba(255,255,255,0.1)">
        <div style="color:#38bdf8;font-weight:800;font-size:18px;letter-spacing:1px">ФитнессОн</div>
        <div style="color:#64748b;font-size:11px;margin-top:3px">АИС учёта товаров и услуг</div>
      </div>
      <nav style="flex:1;padding:8px 0;overflow-y:auto">
        <router-link v-for="n in navItems.filter(x=>allowed.includes(x.id))" :key="n.id" :to="n.path"
          :style="linkStyle(n)">
          <span style="font-size:18px">{{ n.icon }}</span>
          {{ n.label }}
        </router-link>
      </nav>
      <div style="padding:16px;border-top:1px solid rgba(255,255,255,0.1)">
        <div style="color:#e2e8f0;font-size:13px;font-weight:600">{{ auth.user?.fio }}</div>
        <div style="color:#64748b;font-size:11px;margin-top:2px">{{ auth.user?.workspace_name }}</div>
        <div style="color:#64748b;font-size:11px">{{ roleLabel }}</div>
        <button @click="logout" style="margin-top:10px;color:#64748b;background:none;border:1px solid #334155;border-radius:6px;padding:4px 12px;cursor:pointer;font-size:12px">
          Выйти
        </button>
      </div>
    </aside>

    <!-- Main -->
    <div style="flex:1;display:flex;flex-direction:column;overflow:hidden">
      <header style="background:white;border-bottom:1px solid #e2e8f0;padding:0 24px;height:56px;display:flex;align-items:center;justify-content:space-between;flex-shrink:0">
        <h1 style="font-size:18px;font-weight:600;color:#1e293b">
          {{ currentPage?.icon }} {{ currentPage?.label }}
        </h1>
        <div style="display:flex;gap:8px">
          <slot name="actions"/>
          <router-link v-if="route.name==='Clients'" to="/clients/new">
            <button style="padding:8px 16px;background:#2563eb;color:white;border:none;border-radius:8px;font-size:13px;font-weight:600;cursor:pointer">+ Добавить клиента</button>
          </router-link>
        </div>
      </header>
      <main style="flex:1;overflow:auto;padding:24px">
        <router-view/>
      </main>
    </div>
  </div>
  <router-view v-else/>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const auth   = useAuthStore()
const route  = useRoute()
const router = useRouter()

const navItems = [
  { id:'dashboard', icon:'🏠', label:'Главная',   path:'/dashboard' },
  { id:'clients',   icon:'👥', label:'Клиенты',   path:'/clients'   },
  { id:'sales',     icon:'🧾', label:'Продажи',   path:'/sales'     },
  { id:'stock',     icon:'📦', label:'Склад',     path:'/stock'     },
  { id:'reports',   icon:'📊', label:'Отчёты',    path:'/reports'   },
  { id:'settings',  icon:'⚙️', label:'Настройки', path:'/settings'  },
]

const allowed = computed(() => {
  const role = auth.user?.role
  if (role === 'cashier') return ['dashboard','clients','sales']
  if (role === 'manager') return ['dashboard','clients','sales','stock','reports']
  return navItems.map(n=>n.id)
})

const roleLabel   = computed(() => ({ admin:'Администратор', manager:'Управляющий', cashier:'Кассир' }[auth.user?.role]||'')  )
const currentPage = computed(() => navItems.find(n => route.path.startsWith(n.path)))

const linkStyle = (n) => ({
  display:'flex', alignItems:'center', gap:10, padding:'10px 18px',
  background: route.path.startsWith(n.path) ? 'rgba(56,189,248,0.15)' : 'transparent',
  color: route.path.startsWith(n.path) ? '#38bdf8' : '#94a3b8',
  fontSize:'14px', borderLeft: route.path.startsWith(n.path) ? '3px solid #38bdf8' : '3px solid transparent',
  transition:'all 0.15s',
})

function logout() { auth.logout(); router.push('/login') }
</script>
