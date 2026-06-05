<template>
  <div>
    <div style="display:flex;gap:12px;margin-bottom:16px">
      <input v-model="q" placeholder="🔍  Поиск по клиенту или позиции..." class="inp-search" style="flex:1"/>
      <div class="total-badge">Итого: {{ fmt(filtered.reduce((s,x)=>s+x.total_amount,0)) }}</div>
      <button @click="showModal=true" class="btn-primary">+ Новая продажа</button>
    </div>

    <div class="card" style="overflow:auto">
      <table class="table">
        <thead><tr>
          <th v-for="h in ['#','Дата','Клиент','Позиция','Сумма','Скидка','Кассир','Статус']" :key="h">{{ h }}</th>
        </tr></thead>
        <tbody>
          <tr v-for="s in filtered" :key="s.id">
            <td style="color:#94a3b8">{{ s.id }}</td>
            <td style="color:#64748b">{{ s.created_at.slice(0,10) }}</td>
            <td class="bold">{{ s.client_name?.split(' ').slice(0,2).join(' ') }}</td>
            <td>{{ s.items[0]?.name || '—' }}</td>
            <td class="bold">{{ fmt(s.total_amount) }}</td>
            <td style="color:#64748b">{{ s.discount_pct > 0 ? s.discount_pct+'%' : '—' }}</td>
            <td style="font-size:11px;color:#64748b">{{ s.cashier_name?.split(' ')[0] }}</td>
            <td><span class="badge" :class="s.status==='completed'?'success':'danger'">
              {{ s.status === 'completed' ? '✓ Проведена' : '✕ Отменена' }}
            </span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- New Sale Modal -->
    <div v-if="showModal" class="overlay" @click.self="showModal=false">
      <div class="modal">
        <div class="modal-hdr">
          <span style="font-size:15px;font-weight:700;color:#1e293b">Оформление продажи</span>
          <button @click="showModal=false" class="close-btn">✕</button>
        </div>

        <div v-if="!saleResult">
          <div class="field"><label class="lbl">Клиент</label>
            <select v-model="form.client_id" class="sel">
              <option v-for="c in clients" :key="c.id" :value="c.id">{{ c.fio }}</option>
            </select>
          </div>

          <div class="field"><label class="lbl">Тип позиции</label>
            <div style="display:flex;gap:8px">
              <button v-for="t in [{v:'service',l:'Услуга / абонемент'},{v:'product',l:'Товар'}]" :key="t.v"
                @click="form.type=t.v" :class="['type-btn', form.type===t.v ? 'active':'']">{{ t.l }}</button>
            </div>
          </div>

          <div v-if="form.type==='service'" class="field"><label class="lbl">Услуга</label>
            <select v-model="form.service_id" class="sel">
              <option v-for="s in services" :key="s.id" :value="s.id">{{ s.name }} — {{ fmt(s.price) }}</option>
            </select>
          </div>
          <div v-else class="field"><label class="lbl">Товар</label>
            <select v-model="form.product_id" class="sel">
              <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }} — {{ fmt(p.price) }}</option>
            </select>
          </div>

          <div class="field">
            <label class="lbl">Промокод <span style="color:#94a3b8;font-weight:400">(FIT10, FIT20, NEW15)</span></label>
            <input v-model="form.promo" class="inp" :style="`border-color:${promoOk?'#16a34a':'#e2e8f0'}`" placeholder="Введите промокод..." @input="form.promo=form.promo.toUpperCase()"/>
            <div v-if="promoOk" style="color:#16a34a;font-size:11px;margin-top:3px">✓ Скидка {{ promoDisc*100 }}% применена</div>
          </div>

          <div style="background:#f8fafc;border-radius:9px;padding:14px;margin-bottom:16px">
            <div style="display:flex;justify-content:space-between;font-size:12px;color:#64748b;margin-bottom:3px">
              <span>Базовая стоимость</span><span>{{ fmt(basePrice) }}</span>
            </div>
            <div v-if="promoOk" style="display:flex;justify-content:space-between;font-size:12px;color:#16a34a;margin-bottom:3px">
              <span>Скидка</span><span>−{{ fmt(basePrice*promoDisc) }}</span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:15px;font-weight:700;color:#1e293b;border-top:1px solid #e2e8f0;padding-top:8px;margin-top:6px">
              <span>К оплате</span><span style="color:#2563eb">{{ fmt(finalPrice) }}</span>
            </div>
          </div>

          <div style="display:flex;gap:9px;justify-content:flex-end">
            <button @click="showModal=false" class="btn-cancel">Отмена</button>
            <button @click="submitSale" :disabled="submitting" class="btn-primary">
              {{ submitting ? '...' : 'Провести ' + fmt(finalPrice) }}
            </button>
          </div>
        </div>

        <div v-else style="text-align:center;padding:16px 0">
          <div style="font-size:44px;margin-bottom:14px">✅</div>
          <div style="font-size:15px;font-weight:700;color:#16a34a;margin-bottom:6px">Продажа проведена успешно</div>
          <div style="font-size:12px;color:#64748b;line-height:1.8">Данные переданы в ОФД (54-ФЗ)<br/>Синхронизация с 1С выполнена</div>
          <div style="font-size:22px;font-weight:800;color:#1e293b;margin-top:12px">{{ fmt(saleResult.total_amount) }}</div>
          <button @click="closeSale" style="margin-top:18px;padding:9px 28px;background:#2563eb;color:white;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600">Закрыть</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const sales = ref([])
const clients = ref([])
const services = ref([])
const products = ref([])
const q = ref('')
const showModal = ref(false)
const saleResult = ref(null)
const submitting = ref(false)

const form = ref({ client_id: null, type: 'service', service_id: null, product_id: null, promo: '' })

const PROMOS = { FIT10: 0.10, FIT20: 0.20, NEW15: 0.15 }
const promoOk   = computed(() => !!PROMOS[form.value.promo])
const promoDisc = computed(() => PROMOS[form.value.promo] || 0)

const basePrice = computed(() => {
  if (form.value.type === 'service') return services.value.find(s=>s.id===form.value.service_id)?.price || 0
  return products.value.find(p=>p.id===form.value.product_id)?.price || 0
})
const finalPrice = computed(() => Math.round(basePrice.value * (1 - promoDisc.value)))

const filtered = computed(() => {
  const s = q.value.toLowerCase()
  return sales.value.filter(x => !s || x.client_name?.toLowerCase().includes(s) || x.items[0]?.name?.toLowerCase().includes(s))
})

const fmt = n => '₽ ' + Math.round(n).toLocaleString('ru-RU')

onMounted(async () => {
  const [salesRes, clientsRes, svcsRes, prodsRes] = await Promise.all([
    api.get('/sales'),
    api.get('/clients'),
    api.get('/sales/services'),
    api.get('/stock/products'),
  ])
  sales.value    = salesRes.data
  clients.value  = clientsRes.data
  services.value = svcsRes.data
  products.value = prodsRes.data
  form.value.client_id  = clients.value[0]?.id
  form.value.service_id = services.value[0]?.id
  form.value.product_id = products.value[0]?.id
})

async function submitSale() {
  submitting.value = true
  try {
    const item = form.value.type === 'service'
      ? { service_id: form.value.service_id, name: services.value.find(s=>s.id===form.value.service_id)?.name, price: basePrice.value, qty: 1 }
      : { product_id: form.value.product_id, name: products.value.find(p=>p.id===form.value.product_id)?.name, price: basePrice.value, qty: 1 }
    const res = await api.post('/sales', {
      client_id: form.value.client_id,
      workspace_id: auth.user.workspace_id,
      items: [item],
      promo_code: form.value.promo || null,
      discount_pct: promoDisc.value * 100,
    })
    saleResult.value = res.data
    sales.value.unshift(res.data)
  } finally {
    submitting.value = false
  }
}

function closeSale() {
  showModal.value = false
  saleResult.value = null
  form.value = { client_id: clients.value[0]?.id, type: 'service', service_id: services.value[0]?.id, product_id: products.value[0]?.id, promo: '' }
}
</script>

<style scoped>
.card  { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.table { width:100%; border-collapse:collapse; font-size:12px; min-width:700px }
.table thead tr { background:#f8fafc; border-bottom:1px solid #e2e8f0 }
.table th { padding:10px 10px; text-align:left; color:#64748b; font-weight:500; font-size:11px }
.table tbody tr { border-bottom:1px solid #f1f5f9 }
.table td { padding:9px 10px; color:#475569 }
.bold { color:#1e293b!important; font-weight:600 }
.badge { padding:2px 8px; border-radius:8px; font-size:10px; font-weight:500 }
.badge.success { background:#dcfce7; color:#16a34a }
.badge.danger  { background:#fee2e2; color:#dc2626 }
.inp-search  { padding:9px 12px 9px 30px; border:1px solid #e2e8f0; border-radius:8px; font-size:13px; outline:none }
.total-badge { background:white; border-radius:8px; border:1px solid #e2e8f0; padding:9px 16px; font-size:13px; font-weight:600; color:#2563eb; white-space:nowrap; display:flex; align-items:center }
.btn-primary { padding:8px 16px; background:#2563eb; color:white; border:none; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; white-space:nowrap }
.btn-primary:disabled { opacity:0.6; cursor:not-allowed }
.btn-cancel  { padding:8px 18px; border:1px solid #e2e8f0; border-radius:7px; background:white; cursor:pointer; font-size:13px }
.overlay { position:fixed; inset:0; background:rgba(0,0,0,0.5); display:flex; align-items:center; justify-content:center; z-index:999 }
.modal   { background:white; border-radius:16px; padding:26px; width:480px; max-height:88vh; overflow-y:auto; box-shadow:0 20px 60px rgba(0,0,0,0.25) }
.modal-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:18px }
.close-btn { background:none; border:none; cursor:pointer; font-size:18px; color:#94a3b8; padding:4px }
.field { margin-bottom:14px }
.lbl   { display:block; font-size:12px; color:#475569; margin-bottom:5px; font-weight:500 }
.sel   { width:100%; padding:8px 11px; border:1px solid #e2e8f0; border-radius:7px; font-size:13px; outline:none }
.inp   { width:100%; padding:8px 11px; border:1px solid #e2e8f0; border-radius:7px; font-size:13px; outline:none }
.type-btn       { flex:1; padding:7px; border:1px solid #e2e8f0; border-radius:7px; background:white; color:#475569; cursor:pointer; font-size:12px }
.type-btn.active { border-color:#2563eb; background:#eff6ff; color:#2563eb }
</style>
