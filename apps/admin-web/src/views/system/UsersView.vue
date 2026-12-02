<template>
  <div>
    <h2 class="page-title">用户管理</h2>
    <div class="card-panel">
      <el-form inline @submit.prevent>
        <el-form-item label="用户名">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 120px">
            <el-option label="admin" value="admin" />
            <el-option label="hr" value="hr" />
          </el-select>
        </el-form-item>
        <el-button type="primary" @click="create">创建</el-button>
      </el-form>

      <el-table :data="items" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="role" label="角色" width="120" />
        <el-table-column prop="isActive" label="启用" width="100" />
      </el-table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/utils/http'

const items = ref<any[]>([])
const loading = ref(false)
const form = reactive({ username: '', password: '', role: 'hr' })

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/admin/users')
    items.value = data
  } finally {
    loading.value = false
  }
}

async function create() {
  await http.post('/admin/users', form)
  ElMessage.success('已创建')
  form.username = ''
  form.password = ''
  form.role = 'hr'
  await load()
}

onMounted(load)
</script>
