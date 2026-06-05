<template>
  <div style="min-height:100vh;background:#1a2847;display:flex;align-items:center;justify-content:center">
    <div style="background:white;border-radius:16px;padding:40px;width:380px;box-shadow:0 20px 60px rgba(0,0,0,0.3)">
      <div style="text-align:center;margin-bottom:32px">
        <div style="font-size:28px;font-weight:800;color:#1a2847">ФитнессОн</div>
        <div style="color:#64748b;font-size:13px;margin-top:4px">АИС учёта товаров и услуг</div>
      </div>
      <div style="margin-bottom:16px">
        <label class="lbl">Email</label>
        <input v-model="email" type="email" class="inp" @keydown.enter="submit"/>
      </div>
      <div style="margin-bottom:8px">
        <label class="lbl">Пароль</label>
        <input v-model="password" type="password" class="inp" @keydown.enter="submit"/>
      </div>
      <p v-if="error" style="color:#dc2626;font-size:13px;margin:8px 0">{{ error }}</p>
      <button @click="submit" :disabled="loading" class="btn-primary" style="width:100%;margin-top:16px;padding:12px">
        {{ loading ? 'Вход...' : 'Войти в систему' }}
      </button>
      <div style="margin-top:20px;padding:12px;background:#f8fafc;border-radius:8px;font-size:12px;color:#64748b;line-height:1.8">
        <div style="font-weight:600;margin-bottom:2px">Тестовые аккаунты:</div>
        <div>admin@fitnesson.ru / admin123</div>
        <div>manager@fitnesson.ru / manager123</div>
        <div>cashier@fitnesson.ru / cashier123</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth     = useAuthStore()
const router   = useRouter()
const email    = ref('admin@fitnesson.ru')
const password = ref('admin123')
const error    = ref('')
const loading  = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(email.value, password.value)
    router.push('/dashboard')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Ошибка входа'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.lbl  { display:block; font-size:13px; color:#475569; margin-bottom:6px; font-weight:500 }
.inp  { width:100%; padding:10px 14px; border:1px solid #e2e8f0; border-radius:8px; font-size:14px; outline:none; transition:border-color 0.2s }
.inp:focus { border-color:#2563eb; box-shadow:0 0 0 2px rgba(37,99,235,0.15) }
.btn-primary { background:#2563eb; color:white; border:none; border-radius:8px; font-size:15px; font-weight:600; cursor:pointer; transition:filter 0.15s }
.btn-primary:hover { filter:brightness(0.9) }
.btn-primary:disabled { opacity:0.6; cursor:not-allowed }
</style>
