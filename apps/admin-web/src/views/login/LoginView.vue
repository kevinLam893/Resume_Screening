<template>
  <div class="login-wrap">
    <div class="login-card">
      <p class="eyebrow">Aurora · Internal HR</p>
      <h1>简历 AI</h1>
      <p class="desc">公司内部 HR 登录。AI 仅辅助筛选，录用由人确认。</p>
      <el-form @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="username" autocomplete="username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="password" type="password" autocomplete="current-password" show-password />
        </el-form-item>
        <el-button type="primary" class="submit" :loading="loading" @click="onSubmit">登录</el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const username = ref('admin')
const password = ref('admin123')
const loading = ref(false)

async function onSubmit() {
  loading.value = true
  try {
    await auth.login(username.value, password.value)
    router.push('/resumes')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrap {
  min-height: 100%;
  display: grid;
  place-items: center;
  padding: 24px;
}
.login-card {
  width: min(420px, 100%);
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.86), rgba(255, 255, 255, 0.58));
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 22px;
  padding: 28px;
  box-shadow: var(--shadow);
  backdrop-filter: blur(16px);
}
.eyebrow {
  margin: 0 0 8px;
  font-size: 12px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #0f766e;
  font-weight: 600;
}
h1 {
  margin: 0 0 8px;
  font-family: var(--font-display);
  font-size: 36px;
  background: linear-gradient(120deg, #0f766e, #0284c7);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.desc { margin: 0 0 20px; color: var(--muted); line-height: 1.5; }
.submit { width: 100%; margin-top: 4px; }
</style>
