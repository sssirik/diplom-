<template>
  <div>
    <div style="display:flex;gap:8px;margin-bottom:20px">
      <button v-for="t in tabs" :key="t.id" @click="tab=t.id"
        :class="['tab-btn', tab===t.id?'active':'']">{{ t.label }}</button>
    </div>

    <!-- Revenue by club -->
    <div v-if="tab==='revenue'" class="card" style="padding:24px">
      <div style="font-size:15px;font-weight:600;color:#1e293b;margin-bottom:20px">Выручка по клубам</div>
      <div v-for="c in clubData" :key="c.club" style="margin-bottom:18px">
        <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:6px">
          <span style="font-weight:500;color:#1e293b">{{ c.club }}</span>
          <span style="font-weight:600;color:#2563eb">{{ fmt(c.revenue) }}</span>
        </div>
        <div style="background:#f1f5f9;border-radius:4px;height:9px">
          <div :style="`background:#2563eb;width:${Math.round(c.revenue/maxClub*100)}%;height:100%;border-radius:4px`"/>
        </div>
        <div style="font-size:10px;color:#94a3b8;margin-top:3px">{{ Math.round(c.revenue/totalClub*100) }}% от общей выручки</div>
      </div>
      <div style="border-top:1px solid #f1f5f9;padding-top:14px;display:flex;gap:24px;font-size:13px">
        <span style="color:#64748b">Общая выручка: <strong style="color:#2563eb">{{ fmt(totalClub) }}</strong></span>
      </div>
    </div>

    <!-- ABC analysis -->
    <div v-if="tab==='abc'" class="card" style="padding:24px">
      <div style="font-size:15px;font-weight:600;color:#1e293b;margin-bottom:4px">ABC-анализ ассортимента (метод Парето)</div>
      <div style="font-size:12px;color:#64748b;margin-bottom:16px">A — 80% выручки · B — 80–95% · C — остальные позиции</div>
      <div style="display:flex;gap:10px;margin-bottom:18px">
        <div v-for="[g,l,c] in [['A','Ключевые','#2563eb'],['B','Средний','#d97706'],['C','Низкий','#94a3b8']]" :key="g"
          :style="`flex:1;background:${c}18;border-radius:10px;padding:12px 14px;border:1px solid ${c}40`">
          <div :style="`font-size:22px;font-weight:800;color:${c}`">{{ g }}</div>
          <div style="font-size:11px;color:#64748b;margin-top:1px">{{ l }} приоритет</div>
          <div style="font-size:13px;font-weight:600;color:#1e293b;margin-top:3px">{{ abcItems.filter(x=>x.group===g).length }} поз.</div>
        </div>
      </div>
      <table class="table">
        <thead><tr>
          <th v-for="h in ['Позиция','Выручка','Доля','Группа']" :key="h">{{ h }}</th>
        </tr></thead>
        <tbody>
          <tr v-for="item in abcItems" :key="item.name">
            <td class="bold">{{ item.name }}</td>
            <td class="bold">{{ fmt(item.revenue) }}</td>
            <td>
              <div style="display:flex;align-items:center;gap:8px">
                <div style="width:55px;background:#f1f5f9;border-radius:3px;height:5px">
                  <div :style="`background:#2563eb;width:${item.share_pct}%;height:100%;border-radius:3px`"/>
                </div>
                <span style="color:#64748b;font-size:11px">{{ item.share_pct }}%</span>
              </div>
            </td>
            <td>
              <span :style="`background:${item.group==='A'?'#eff6ff':item.group==='B'?'#fffbeb':'#f1f5f9'};color:${item.group==='A'?'#2563eb':item.group==='B'?'#d97706':'#64748b'};padding:2px 9px;border-radius:6px;font-size:11px;font-weight:700`">
                {{ item.group }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'

const tab = ref('revenue')
const tabs = [{ id:'revenue', label:'Продажи по клубам' }, { id:'abc', label:'ABC-анализ' }]

const clubData = ref([])
const abcItems = ref([])

onMounted(async () => {
  const [clubRes, abcRes] = await Promise.all([
    api.get('/reports/sales-by-club'),
    api.get('/reports/abc'),
  ])
  clubData.value = clubRes.data
  abcItems.value = abcRes.data
})

const fmt = n => '₽ ' + Math.round(n).toLocaleString('ru-RU')
const totalClub = computed(() => clubData.value.reduce((s,x)=>s+x.revenue,0))
const maxClub   = computed(() => Math.max(...clubData.value.map(c=>c.revenue),1))
</script>

<style scoped>
.card  { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.table { width:100%; border-collapse:collapse; font-size:12px }
.table thead tr { background:#f8fafc; border-bottom:1px solid #e2e8f0 }
.table th { padding:9px 12px; text-align:left; color:#64748b; font-weight:500; font-size:11px }
.table tbody tr { border-bottom:1px solid #f1f5f9 }
.table td { padding:9px 12px; color:#475569 }
.bold { font-weight:600; color:#1e293b }
.tab-btn { padding:7px 20px; border-radius:8px; border:1px solid #e2e8f0; cursor:pointer; font-size:13px; font-weight:500; background:white; color:#475569 }
.tab-btn.active { background:#2563eb; color:white; border-color:#2563eb }
</style>
