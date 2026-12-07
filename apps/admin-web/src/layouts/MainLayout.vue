<template>
  <el-container class="layout">
    <el-aside width="240px" class="aside">
      <div class="brand-block">
        <div class="brand">简历 AI</div>
        <div class="brand-sub">Aurora · 内部 HR 工具</div>
      </div>
      <el-menu :default-active="route.path" router class="side-menu">
        <el-menu-item index="/resumes">简历列表</el-menu-item>
        <el-menu-item index="/ingest">导入简历</el-menu-item>
        <el-menu-item index="/chat">AI 对话检索</el-menu-item>
        <el-menu-item v-if="auth.isAdmin" index="/users">用户管理</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container class="main-wrap">
      <el-header class="header">
        <span class="muted">AI 仅辅助筛选，录用由 HR 确认</span>
        <div class="right">
          <span>{{ auth.user?.username }} ({{ auth.user?.role }})</span>
          <el-button link type="primary" @click="onLogout">退出</el-button>
        </div>
      </el-header>
      <el-main class="main">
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
.layout { height: 100%; background: transparent; }
.aside {
  background:
    linear-gradient(165deg, rgba(4, 24, 32, 0.92), rgba(8, 47, 53, 0.88)),
    linear-gradient(180deg, rgba(45, 212, 191, 0.18), transparent 40%);
  color: #e7fffb;
  border-right: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: inset -1px 0 0 rgba(45, 212, 191, 0.15);
  backdrop-filter: blur(18px);
}
.brand-block { padding: 26px 18px 18px; }
.brand {
  font-family: var(--font-display);
  font-size: 30px;
  line-height: 1.05;
  background: linear-gradient(120deg, #ecfeff, #5eead4 45%, #38bdf8 80%);
  background-size: 200% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  animation: sheen 6s linear infinite;
}
.brand-sub {
  margin-top: 8px;
  color: rgba(226, 255, 249, 0.65);
  font-size: 12px;
}
.side-menu {
  border-right: none;
  background: transparent;
  padding: 0 10px;
}
.aside :deep(.el-menu-item) {
  color: rgba(231, 255, 251, 0.78);
  border-radius: 12px;
  margin-bottom: 6px;
}
.aside :deep(.el-menu-item.is-active) {
  background: linear-gradient(120deg, rgba(45, 212, 191, 0.35), rgba(56, 189, 248, 0.25)) !important;
  color: #ecfeff;
  font-weight: 600;
}
.main-wrap { background: transparent; }
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255, 255, 255, 0.28);
  border-bottom: 1px solid rgba(255, 255, 255, 0.35);
  backdrop-filter: blur(12px);
}
.main {
  background: transparent;
  padding: 18px 20px 28px;
}
.right { display: flex; gap: 12px; align-items: center; }
.muted { color: rgba(15, 28, 36, 0.7); font-size: 13px; }
</style>
