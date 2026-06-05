<template>
  <div style="max-width:700px">
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:20px">
      <router-link to="/clients" style="color:#2563eb;font-size:13px">← Клиенты</router-link>
    </div>

    <div v-if="client" class="card" style="margin-bottom:16px;padding:24px">
      <!-- Header -->
      <div style="display:flex;align-items:center;gap:16px;margin-bottom:20px;padding-bottom:16px;border-bottom:1px solid #f1f5f9">
        <div class="avatar">{{ initials }}</div>
        <div>
          <div style="font-size:18px;font-weight:700;color:#1e293b">{{ client.fio }}</div>
          <div style="font-size:13px;color:#64748b;margin-top:2px">Клуб #{{ client.workspace_id }}</div>
        </div>
      </div>

      <!-- Fields -->
      <div v-for="[label,val] in fields" :key="label" class="field-row">
        <span class="field-lbl">{{ label }}</span>
        <span class="field-val">{{ val }}</span>
      </div>
    </div>

    <!-- Subscriptions -->
    <div class="card" style="padding:24px;margin-bottom:16px">
      <div style="font-size:15px;font-weight:600;color:#1e293b;margin-bottom:14px">Абонементы</div>
      <div v-if="!client?.subscriptions?.length" style="color:#94a3b8;font-size:13px">Абонементов нет</div>
      <div v-for="sub in client?.subscriptions" :key="sub.id" style="background:#f8fafc;border-radius:10px;padding:14px;margin-bottom:10px">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
          <span style="font-size:14px;font-weight:600;color:#1e293b">{{ sub.service_name || 'Абонемент' }}</span>
          <span :class="'badge ' + sub.status">{{ statusLabel(sub.status) }}</span>
        </div>
        <div style="font-size:12px;color:#64748b;line-height:1.8">
          <div>Период: {{ sub.start_date }} — {{ sub.end_date }}</div>
          <div v-if="sub.frozen_days">Использовано дней заморозки: {{ sub.frozen_days }}</div>
        </div>

        <!-- Freeze controls -->
        <div v-if="sub.status === 'active'" style="margin-top:12px">
          <button v-if="!freezing[sub.id]" @click="freezing[sub.id]=true"
            style="padding:6px 14px;border:1px solid #d97706;border-radius:7px;background:#fffbeb;color:#d97706;cursor:pointer;font-size:12px;font-weight:500">
            ❄️ Оформить заморозку
          </button>
          <div v-else style="background:#fffbeb;border-radius:9px;padding:12px;border:1px solid #fde68a;margin-top:8px">
            <div style="font-size:12px;font-weight:600;color:#d97706;margin-bottom:8px">Заморозка абонемента</div>
            <label style="font-size:12px;color:#475569">Количество дней: <strong>{{ freezeDays[sub.id]||14 }}</strong></label>
            <input type="range" min="1" max="30" :value="freezeDays[sub.id]||14" @input="e => freezeDays[sub.id]=+e.target.value" style="width:100%;margin:8px 0"/>
            <div style="font-size:11px;color:#64748b;margin-bottom:8px">
              Новая дата окончания: <strong>{{ newEndDate(sub) }}</strong>
            </div>
            <div style="display:flex;gap:8px">
              <button @click="freezing[sub.id]=false" class="btn-cancel">Отмена</button>
              <button @click="doFreeze(sub)" class="btn-freeze">Заморозить</button>
            </div>
          </div>
        </div>
        <div v-if="sub.status==='frozen'" style="margin-top:10px">
          <button @click="doUnfreeze(sub)" style="padding:6px 14px;border:1px solid #16a34a;border-radius:7px;background:#f0fdf4;color:#16a34a;cursor:pointer;font-size:12px">
            ▶ Разморозить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'

const route  = useRoute()
const client = ref(null)
const freezing  = reactive({})
const freezeDays = reactive({})

onMounted(async () => {
  const res = await api.get(`/clients/${route.params.id}`)
  client.value = res.data
})

const initials = computed(() => client.value?.fio.split(' ').map(w=>w[0]).slice(0,2).join('') || '')
const fields   = computed(() => client.value ? [
  ['Телефон', client.value.phone],
  ['E-mail',  client.value.email || '—'],
  ['Дата рождения', client.value.birth_date || '—'],
] : [])

const statusLabel = s => ({ active:'Активен', expired:'Истёк', frozen:'Заморожен' }[s]||s)

function newEndDate(sub) {
  if (!sub.end_date) return '—'
  const d = new Date(sub.end_date)
  d.setDate(d.getDate() + (freezeDays[sub.id]||14))
  return d.toISOString().slice(0,10)
}

async function doFreeze(sub) {
  await api.post(`/clients/${client.value.id}/subscriptions/${sub.id}/freeze`, { days: freezeDays[sub.id]||14 })
  const res = await api.get(`/clients/${route.params.id}`)
  client.value = res.data
  freezing[sub.id] = false
}

async function doUnfreeze(sub) {
  await api.post(`/clients/${client.value.id}/subscriptions/${sub.id}/unfreeze`)
  const res = await api.get(`/clients/${route.params.id}`)
  client.value = res.data
}
</script>

<style scoped>
.card { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.avatar { width:52px; height:52px; border-radius:50%; background:#eff6ff; display:flex; align-items:center; justify-content:center; font-size:18px; font-weight:700; color:#2563eb; flex-shrink:0 }
.field-row { display:flex; border-bottom:1px solid #f8fafc; padding:9px 0; font-size:13px }
.field-lbl { width:160px; color:#64748b }
.field-val { color:#1e293b; font-weight:500 }
.badge { padding:2px 10px; border-radius:12px; font-size:11px; font-weight:500 }
.badge.active  { background:#dcfce7; color:#16a34a }
.badge.expired { background:#fee2e2; color:#dc2626 }
.badge.frozen  { background:#fef3c7; color:#d97706 }
.btn-cancel { flex:1; padding:7px; border:1px solid #e2e8f0; border-radius:7px; background:white; cursor:pointer; font-size:12px }
.btn-freeze { flex:1; padding:7px; border:none; border-radius:7px; background:#d97706; color:white; cursor:pointer; font-size:12px; font-weight:600 }
</style>
