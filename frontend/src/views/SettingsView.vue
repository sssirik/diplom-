<template>
  <div style="max-width:560px">
    <div class="card" style="padding:24px;margin-bottom:16px">
      <div class="section-title">Профиль пользователя</div>
      <div v-for="[k,v] in userFields" :key="k" class="field-row">
        <span class="field-lbl">{{ k }}</span><span class="field-val">{{ v }}</span>
      </div>
    </div>
    <div class="card" style="padding:24px">
      <div class="section-title">Системная информация</div>
      <div v-for="[k,v] in sysInfo" :key="k" class="field-row">
        <span class="field-lbl">{{ k }}</span><span class="field-val">{{ v }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const roleMap = { admin:'Администратор системы', manager:'Управляющий клуба', cashier:'Кассир' }

const userFields = computed(() => [
  ['ФИО',            auth.user?.fio],
  ['Email',          auth.user?.email],
  ['Роль',           roleMap[auth.user?.role]||auth.user?.role],
  ['Клуб / Филиал',  auth.user?.workspace_name],
  ['ID пользователя',auth.user?.user_id],
])

const sysInfo = [
  ['Версия АИС',     '1.0.0 (2026)'],
  ['Backend',        'Python 3.11 + FastAPI'],
  ['Frontend',       'Vue.js 3 + Vite'],
  ['СУБД',           'SQLite (PostgreSQL-совместимо)'],
  ['Аутентификация', 'JWT + bcrypt'],
  ['Специальность',  '09.02.07 ИСиП'],
  ['Организация',    'ООО «ФитнессОн»'],
]
</script>

<style scoped>
.card { background:white; border-radius:12px; border:1px solid #e2e8f0 }
.section-title { font-size:14px; font-weight:600; color:#1e293b; margin-bottom:14px }
.field-row { display:flex; border-bottom:1px solid #f1f5f9; padding:9px 0; font-size:13px }
.field-lbl { width:200px; color:#64748b }
.field-val { color:#1e293b; font-weight:500 }
</style>
