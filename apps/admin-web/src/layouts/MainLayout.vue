<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="brand">简历 AI 管理</div>
      <el-menu :default-active="route.path" router>
        <el-menu-item index="/resumes">简历列表</el-menu-item>
        <el-menu-item index="/ingest">导入简历</el-menu-item>
        <el-menu-item index="/jobs">入库任务</el-menu-item>
        <el-menu-item index="/chat">AI 对话检索</el-menu-item>
        <el-menu-item v-if="auth.isAdmin" index="/users">用户管理</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="muted">内部 HR 工具</span>
        <div class="right">
          <span>{{ auth.user?.username }} ({{ auth.user?.role }})</span>
          <el-button link type="primary" @click="onLogout">退出</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

function onLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100%; }
.aside {
  background: #0f172a;
  color: #fff;
}
.brand {
  padding: 20px 16px;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.aside :deep(.el-menu) {
  border-right: none;
  background: transparent;
}
.aside :deep(.el-menu-item) { color: #cbd5e1; }
.aside :deep(.el-menu-item.is-active) {
  background: #134e4a !important;
  color: #fff;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid var(--line);
}
.right { display: flex; gap: 12px; align-items: center; }
.muted { color: var(--muted); }
</style>
