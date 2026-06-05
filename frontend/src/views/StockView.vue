<template>
  <div>
    <div class="grid4" style="margin-bottom:20px">
      <div class="kpi-card" v-for="k in kpis" :key="k.title">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
          <div :style="`width:36px;height:36px;border-radius:9px;background:${k.color}18;display:flex;align-items:center;justify-content:center;font-size:18px`">{{ k.icon }}</div>
          <span style="font-size:12px;color:#64748b">{{ k.title }}</span>
        </div>
        <div style="font-size:24px;font-weight:700;color:#1e293b">{{ k.value }}</div>
      </div>
    </div>

    <div style="display:flex;justify-content:flex-end;margin-bottom:12px">
      <button @click="showModal=true" style="padding:8px 16px;background:#16a34a;color:white;border:none;border-radius:8px;font-size:13px;font-weight:600;cursor:pointer">
        + Приход товара
      </button>
    </div>

    <div class="card" style="overflow:hidden">
      <table class="table">
        <thead><tr>
          <th v-for="h in ['Наименование','Категория','Цена','Остаток','Стоимость запаса','Статус']" :key="h">{{ h }}</th>
        </tr></thead>
        <tbody>
          <tr v-for="p in products" :key="p.id">
            <td class="bold">{{ p.name }}</td>
            <td>{{ p.category }}</td>
            <td>{{ fmt(p.price) }}</td>
            <td>
              <span :style="`font-weight:700;font-size:15px;color:${p.stock<5?'#dc2626':p.stock<10?'#d97706':'#1e293b'}`">{{ p.stock }}</span>
              <span style="color:#94a3b8;font-size:11px"> шт</span>
            </td>
            <td>{{ fmt(p.price * p.stock) }}</td>
            <td>
              <span v-if="p.stock<5"  class="badge danger">Критично</span>
              <span v-else-if="p.stock<10" class="badge warning">Мало</span>
              <span v-else class="badge success">В наличии</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Stock In Modal -->
    <div v-if="showModal" class="overlay" @click.self="showModal=false">
      <div class="modal">
        <div class="modal-hdr">
          <span style="font-size:15px;font-weight:700;color:#1e293b">Приход товара на склад</span>
          <button @click="showModal=false" class="close-btn">✕</button>
        </div>
        <div v-if="!doneMsg">
          <div class="field"><label class="lbl">Товар</label>
            <select v-model="form.product_id" class="sel">
              <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }} (остаток: {{ p.stock }} шт.)</option>
            </select>
          </div>
          <div class="field">
            <label class="lbl">Количество: <strong>{{ form.qty }}</strong> шт.</label>
            <input type="range" min="1" max="200" v-model.number="form.qty" style="width:100%"/>
          </div>
          <div class="field"><label class="lbl">Закупочная цена, ₽ (необязательно)</label>
            <input v-model="form.price" type="number" class="inp" placeholder="0"/>
          </div>
          <div class="field"><label class="lbl">Примечание</label>
            <input v-model="form.note" class="inp" placeholder="Поставщик, накладная №..."/>
          </div>
          <div v-if="form.product_id" style="background:#f0fdf4;border-radius:9px;padding:11px 14px;margin-bottom:16px;border:1px solid #bbf7d0;font-size:12px">
            После проведения: остаток
            <strong>{{ curStock }} → {{ curStock + form.qty }} шт.</strong>
          </div>
          <div style="display:flex;gap:9px;justify-content:flex-end">
            <button @click="showModal=false" class="btn-cancel">Отмена</button>
            <button @click="submitIn" class="btn-green">Провести накладную</button>
          </div>
        </div>
        <div v-else style="text-align:center;padding:16px 0">
          <div style="font-size:44px;margin-bottom:14px">📦</div>
          <div style="font-size:15px;font-weight:700;color:#16a34a;margin-bottom:6px">Накладная проведена</div>
          <div style="font-size:12px;color:#64748b;margin-bottom:12px">{{ doneMsg }}</div>
          <div style="font-size:11px;color:#94a3b8">Операция записана в StockOperation · Средневзвешенная цена пересчитана</div>
          <button @click="closeModal" style="margin-top:18px;padding:9px 28px;background:#16a34a;color:white;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600">Закрыть</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'

const products = ref([])
const showModal = ref(false)
const doneMsg   = ref('')
const form = ref({ product_id: null, qty: 10, price: '', note: '' })

onMounted(async () => {
  const res = await api.get('/stock/products')
  products.value = res.data
  form.value.product_id = products.value[0]?.id
})

const fmt = n => '₽ ' + Math.round(n).toLocaleString('ru-RU')
const curStock = computed(() => products.value.find(p=>p.id===form.value.product_id)?.stock || 0)

const kpis = computed(() => [
  { icon:'📦', title:'Позиций в каталоге',  value: products.value.length, color:'#2563eb' },
  { icon:'⚠️', title:'Мало остатков',       value: products.value.filter(p=>p.stock<10).length, color:'#dc2626' },
  { icon:'✅', title:'В наличии',           value: products.value.filter(p=>p.stock>=10).length, color:'#16a34a' },
  { icon:'💰', title:'Стоимость склада',    value: fmt(products.value.reduce((s,p)=>s+p.price*p.stock,0)), color:'#d97706' },
])

async function submitIn() {
  const prod = products.value.find(p=>p.id===form.value.product_id)
  const res = await api.post('/stock/in', { product_id: form.value.product_id, qty: form.value.qty, price: form.value.price||null, note: form.value.note||null })
  doneMsg.value = `${prod?.name} · Поступило ${form.value.qty} шт. · Новый остаток: ${res.data.new_stock} шт.`
  const updated = await api.get('/stock/products')
  products.value = updated.data
}

function closeModal() {
  showModal.value = false
  doneMsg.value = ''
  form.value = { product_id: products.value[0]?.id, qty: 10, price: '', note: '' }
}
</script>

<style scoped>
.grid4 { display:grid; grid-template-columns:repeat(4,1fr); gap:16px }
.kpi-card { background:white; border-radius:12px; padding:16px; border:1px solid #e2e8f0 }
.card  { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.table { width:100%; border-collapse:collapse; font-size:12px }
.table thead tr { background:#f8fafc; border-bottom:1px solid #e2e8f0 }
.table th { padding:10px 14px; text-align:left; color:#64748b; font-weight:500; font-size:11px }
.table tbody tr { border-bottom:1px solid #f1f5f9 }
.table td { padding:10px 14px; color:#475569 }
.bold { font-weight:500; color:#1e293b }
.badge { padding:2px 8px; border-radius:6px; font-size:10px; font-weight:500 }
.badge.success { background:#dcfce7; color:#16a34a }
.badge.warning { background:#fef3c7; color:#d97706 }
.badge.danger  { background:#fee2e2; color:#dc2626 }
.overlay { position:fixed; inset:0; background:rgba(0,0,0,0.5); display:flex; align-items:center; justify-content:center; z-index:999 }
.modal   { background:white; border-radius:16px; padding:26px; width:460px; max-height:88vh; overflow-y:auto; box-shadow:0 20px 60px rgba(0,0,0,0.25) }
.modal-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:18px }
.close-btn { background:none; border:none; cursor:pointer; font-size:18px; color:#94a3b8; padding:4px }
.field { margin-bottom:14px }
.lbl   { display:block; font-size:12px; color:#475569; margin-bottom:5px; font-weight:500 }
.sel   { width:100%; padding:8px 11px; border:1px solid #e2e8f0; border-radius:7px; font-size:13px; outline:none }
.inp   { width:100%; padding:8px 11px; border:1px solid #e2e8f0; border-radius:7px; font-size:13px; outline:none }
.btn-cancel { padding:8px 18px; border:1px solid #e2e8f0; border-radius:7px; background:white; cursor:pointer; font-size:13px }
.btn-green  { padding:8px 18px; border:none; border-radius:7px; background:#16a34a; color:white; cursor:pointer; font-size:13px; font-weight:600 }
</style>
