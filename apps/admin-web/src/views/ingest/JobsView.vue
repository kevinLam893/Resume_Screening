<template>
  <div>
    <h2 class="page-title">入库任务</h2>
    <div class="card-panel">
      <el-table :data="items" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="resumeId" label="简历ID" width="100" />
        <el-table-column prop="errorMessage" label="错误" />
        <el-table-column prop="createdAt" label="时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button link type="primary" @click="show(row)">日志</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pager">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="total"
          :page-size="20"
          :current-page="page"
          @current-change="(p:number) => { page = p; load() }"
        />
      </div>
    </div>

    <el-dialog v-model="visible" title="任务日志" width="640px">
      <pre>{{ current?.logs || '无日志' }}</pre>
      <p v-if="current?.payload">Payload: {{ current.payload }}</p>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import http from '@/utils/http'

const items = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const visible = ref(false)
const current = ref<any>(null)

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/ingest/jobs', { params: { page: page.value, pageSize: 20 } })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function show(row: any) {
  const { data } = await http.get(`/ingest/jobs/${row.id}`)
  current.value = data
  visible.value = true
}

onMounted(load)
</script>

<style scoped>
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
pre { white-space: pre-wrap; background: #f8fafc; padding: 12px; border-radius: 8px; }
</style>
