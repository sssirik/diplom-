<template>
  <div>
    <div style="display:flex;gap:12px;margin-bottom:16px">
      <div style="position:relative;flex:1">
        <span style="position:absolute;left:12px;top:10px;color:#94a3b8">🔍</span>
        <input v-model="q" placeholder="Поиск по имени или телефону..." class="inp-search" @input="load"/>
      </div>
      <router-link to="/clients/new">
        <button class="btn-primary">+ Добавить клиента</button>
      </router-link>
    </div>

    <div class="card" style="overflow:hidden">
      <table class="table">
        <thead><tr>
          <th v-for="h in ['ФИО','Телефон','E-mail','Клуб','Абонемент','Статус','']" :key="h">{{ h }}</th>
        </tr></thead>
        <tbody>
          <tr v-for="c in clients" :key="c.id" class="clickable" @click="go(c.id)">
            <td class="bold">{{ c.fio }}</td>
            <td>{{ c.phone }}</td>
            <td>{{ c.email }}</td>
            <td style="font-size:11px;color:#64748b">Клуб #{{ c.workspace_id }}</td>
            <td>{{ lastSub(c)?.service_name || '—' }}</td>
            <td><span v-if="lastSub(c)" :class="'badge ' + lastSub(c).status">{{ statusLabel(lastSub(c).status) }}</span></td>
            <td><button class="btn-sm" @click.stop="go(c.id)">Открыть →</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div style="font-size:12px;color:#94a3b8;margin-top:8px">Показано {{ clients.length }} клиентов</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const clients = ref([])
const q       = ref('')
const router  = useRouter()

async function load() {
  const res = await api.get('/clients', { params: { q: q.value || undefined } })
  clients.value = res.data
}

onMounted(load)

const lastSub    = c => c.subscriptions?.at(-1)
const go         = id => router.push(`/clients/${id}`)
const statusLabel= s => ({ active:'Активен', expired:'Истёк', frozen:'Заморожен' }[s]||s)
</script>

<style scoped>
.card  { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.table { width:100%; border-collapse:collapse; font-size:12px }
.table thead tr { background:#f8fafc; border-bottom:1px solid #e2e8f0 }
.table th { padding:10px 14px; text-align:left; color:#64748b; font-weight:500; font-size:11px }
.table tbody tr { border-bottom:1px solid #f1f5f9 }
.table td { padding:10px 14px }
.bold  { font-weight:500; color:#1e293b }
.clickable { cursor:pointer }
.clickable:hover { background:#f8fafc }
.btn-primary { padding:8px 16px; background:#2563eb; color:white; border:none; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; white-space:nowrap }
.btn-sm  { background:none; border:1px solid #e2e8f0; border-radius:6px; padding:3px 10px; cursor:pointer; font-size:11px; color:#64748b }
.inp-search { width:100%; padding:9px 12px 9px 36px; border:1px solid #e2e8f0; border-radius:8px; font-size:13px; outline:none }
.badge { padding:2px 10px; border-radius:12px; font-size:11px; font-weight:500 }
.badge.active  { background:#dcfce7; color:#16a34a }
.badge.expired { background:#fee2e2; color:#dc2626 }
.badge.frozen  { background:#fef3c7; color:#d97706 }
</style>
