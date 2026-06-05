<template>
  <div>
    <!-- KPI Cards -->
    <div class="grid4" style="margin-bottom:20px">
      <div class="card kpi" v-for="k in kpis" :key="k.title">
        <div style="display:flex;align-items:center;gap:10;margin-bottom:10px">
          <div :style="`width:38px;height:38px;border-radius:10px;background:${k.color}18;display:flex;align-items:center;justify-content:center;font-size:20px`">{{ k.icon }}</div>
          <span style="font-size:12px;color:#64748b">{{ k.title }}</span>
        </div>
        <div style="font-size:26px;font-weight:700;color:#1e293b">{{ k.value }}</div>
        <div style="font-size:11px;color:#94a3b8;margin-top:3px">{{ k.sub }}</div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:2fr 1fr;gap:16px;margin-bottom:20px">
      <!-- Bar chart -->
      <div class="card">
        <div class="card-title">Выручка по дням (май 2026)</div>
        <div style="display:flex;align-items:flex-end;gap:5px;height:130px;margin-top:8px">
          <div v-for="d in chartDays" :key="d.date" style="flex:1;display:flex;flex-direction:column;align-items:center;gap:3px">
            <div :style="`background:#2563eb;border-radius:3px 3px 0 0;width:100%;min-height:4px`" :title="fmt(d.val)"
              :ref="el => { if(el) el.style.height = Math.round(d.val/maxDay*120)+2+'px' }"/>
            <span style="font-size:9px;color:#94a3b8;transform:rotate(-30deg);white-space:nowrap">{{ d.date.slice(5) }}</span>
          </div>
        </div>
      </div>

      <!-- Category breakdown -->
      <div class="card">
        <div class="card-title">Структура выручки</div>
        <div v-for="(val,cat) in catTotals" :key="cat" style="margin-bottom:12px;margin-top:12px">
          <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px">
            <span>{{ cat }}</span><span style="color:#64748b">{{ Math.round(val/totalRev*100) }}%</span>
          </div>
          <div style="background:#f1f5f9;border-radius:4px;height:7px">
            <div :style="`background:${catColor(cat)};width:${Math.round(val/totalRev*100)}%;height:100%;border-radius:4px`"/>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent sales -->
    <div class="card">
      <div class="card-title" style="margin-bottom:14px">Последние продажи</div>
      <table class="table">
        <thead><tr>
          <th v-for="h in ['Дата','Клиент','Позиция','Сумма','Клуб','Статус']" :key="h">{{ h }}</th>
        </tr></thead>
        <tbody>
          <tr v-for="s in recentSales" :key="s.id">
            <td style="color:#64748b">{{ s.created_at.slice(0,10) }}</td>
            <td class="bold">{{ s.client_name?.split(' ').slice(0,2).join(' ') }}</td>
            <td>{{ s.items[0]?.name || '—' }}</td>
            <td class="bold">{{ fmt(s.total_amount) }}</td>
            <td style="font-size:11px;color:#64748b">{{ s.workspace_id }}</td>
            <td><span class="badge success">✓ {{ s.status === 'completed' ? 'Проведена' : s.status }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'

const sales = ref([])

onMounted(async () => {
  const res = await api.get('/sales')
  sales.value = res.data
})

const fmt = n => '₽ ' + Math.round(n).toLocaleString('ru-RU')

const totalRev    = computed(() => sales.value.reduce((s,x)=>s+x.total_amount,0))
const recentSales = computed(() => sales.value.slice(0,8))

const catColor = cat => ({ 'Абонемент Годовой':'#2563eb','Абонемент Полугодовой':'#2563eb','Абонемент Месячный':'#2563eb','Персональная тренировка':'#d97706','Групповое занятие':'#d97706' }[cat] || '#16a34a')

const catTotals = computed(() => {
  const t = {}
  sales.value.forEach(s => s.items.forEach(i => {
    const cat = i.name.includes('Абонемент') ? 'Абонементы' : i.name.includes('ренировк') || i.name.includes('занятие') || i.name.includes('SPA') ? 'Услуги' : 'Товары'
    t[cat] = (t[cat]||0) + i.price * i.qty
  }))
  return t
})

const chartDays = computed(() => {
  const m = {}
  sales.value.forEach(s => { const d = s.created_at.slice(0,10); m[d]=(m[d]||0)+s.total_amount })
  return Object.entries(m).sort((a,b)=>a[0].localeCompare(b[0])).slice(-10).map(([date,val])=>({date,val}))
})
const maxDay = computed(() => Math.max(...chartDays.value.map(d=>d.val),1))

const kpis = computed(() => [
  { icon:'💰', title:'Общая выручка',   value: fmt(totalRev.value),    sub:'Все клубы за период',     color:'#2563eb' },
  { icon:'🧾', title:'Всего продаж',    value: sales.value.length,     sub:'завершённых транзакций',   color:'#16a34a' },
  { icon:'💳', title:'Средний чек',     value: fmt(totalRev.value / (sales.value.length||1)), sub:'на одну продажу', color:'#d97706' },
  { icon:'📊', title:'Продаж сегодня', value: sales.value.filter(s=>s.created_at.slice(0,10)==='2026-05-29').length, sub:'за текущий день', color:'#8b5cf6' },
])
</script>

<style scoped>
.grid4 { display:grid; grid-template-columns:repeat(4,1fr); gap:16px }
.card  { background:white; border-radius:12px; padding:18px; border:1px solid #e2e8f0 }
.card-title { font-size:14px; font-weight:600; color:#1e293b }
.kpi   { }
.table { width:100%; border-collapse:collapse; font-size:12px }
.table thead tr { border-bottom:1px solid #f1f5f9 }
.table th { padding:8px 10px; text-align:left; color:#64748b; font-weight:500 }
.table tbody tr { border-bottom:1px solid #f8fafc }
.table td { padding:9px 10px; color:#475569 }
.bold  { color:#1e293b!important; font-weight:500 }
.badge { padding:2px 8px; border-radius:8px; font-size:11px; font-weight:500 }
.badge.success { background:#dcfce7; color:#16a34a }
</style>
