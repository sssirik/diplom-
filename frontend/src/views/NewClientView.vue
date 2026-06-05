<template>
  <div style="max-width:520px">
    <router-link to="/clients" style="color:#2563eb;font-size:13px;display:block;margin-bottom:16px">← Клиенты</router-link>
    <div class="card" style="padding:28px">
      <div style="font-size:16px;font-weight:700;color:#1e293b;margin-bottom:20px">Новый клиент</div>
      <div class="field" v-for="f in fields" :key="f.key">
        <label class="lbl">{{ f.label }}</label>
        <input v-model="form[f.key]" :type="f.type||'text'" class="inp" :placeholder="f.placeholder||''"/>
      </div>
      <div class="field"><label class="lbl">Клуб</label>
        <select v-model="form.workspace_id" class="inp">
          <option v-for="w in workspaces" :key="w.id" :value="w.id">{{ w.name }}</option>
        </select>
      </div>
      <p v-if="error" style="color:#dc2626;font-size:13px;margin-bottom:12px">{{ error }}</p>
      <div style="display:flex;gap:10px;justify-content:flex-end">
        <router-link to="/clients"><button class="btn-cancel">Отмена</button></router-link>
        <button @click="save" class="btn-primary" :disabled="loading">{{ loading?'...':'Сохранить клиента' }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../api'

const router    = useRouter()
const auth      = useAuthStore()
const workspaces= ref([])
const loading   = ref(false)
const error     = ref('')
const form = ref({ fio:'', phone:'', email:'', birth_date:'', workspace_id: null })

const fields = [
  { key:'fio',        label:'ФИО',            placeholder:'Иванов Иван Иванович' },
  { key:'phone',      label:'Телефон',        placeholder:'+7 (___) ___-__-__' },
  { key:'email',      label:'E-mail',         type:'email' },
  { key:'birth_date', label:'Дата рождения',  type:'date' },
]

onMounted(async () => {
  const res = await api.get('/users/workspaces')
  workspaces.value = res.data
  form.value.workspace_id = auth.user?.workspace_id || res.data[0]?.id
})

async function save() {
  if (!form.value.fio.trim()) { error.value='Введите ФИО'; return }
  loading.value = true; error.value = ''
  try {
    await api.post('/clients', form.value)
    router.push('/clients')
  } catch(e) {
    error.value = e.response?.data?.detail || 'Ошибка сохранения'
  } finally { loading.value = false }
}
</script>

<style scoped>
.card { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.field { margin-bottom:14px }
.lbl   { display:block; font-size:12px; color:#475569; margin-bottom:5px; font-weight:500 }
.inp   { width:100%; padding:9px 12px; border:1px solid #e2e8f0; border-radius:8px; font-size:13px; outline:none }
.inp:focus { border-color:#2563eb }
.btn-primary { padding:9px 20px; background:#2563eb; color:white; border:none; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer }
.btn-primary:disabled { opacity:0.6; cursor:not-allowed }
.btn-cancel  { padding:9px 20px; border:1px solid #e2e8f0; border-radius:8px; background:white; cursor:pointer; font-size:13px }
</style>
