<template>
  <div>
    <h2 class="page-title">简历列表</h2>
    <div class="card-panel filters">
      <el-input v-model="keyword" placeholder="关键词" clearable style="width: 180px" />
      <el-input v-model="skill" placeholder="技能" clearable style="width: 140px" />
      <el-input-number v-model="yearsMin" :min="0" :max="50" placeholder="最低年限" controls-position="right" />
      <el-select v-model="status" clearable placeholder="状态" style="width: 140px">
        <el-option label="indexed" value="indexed" />
        <el-option label="failed" value="failed" />
        <el-option label="pending" value="pending" />
        <el-option label="archived" value="archived" />
      </el-select>
      <el-select v-model="source" clearable placeholder="来源" style="width: 140px">
        <el-option label="upload" value="upload" />
        <el-option label="url" value="url" />
        <el-option label="email" value="email" />
      </el-select>
      <el-button type="primary" @click="load">查询</el-button>
      <el-button @click="$router.push('/ingest')">导入</el-button>
    </div>

    <div class="card-panel" style="margin-top: 12px">
      <el-table :data="items" v-loading="loading" @row-click="goDetail">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="yearsExperience" label="年限" width="90" />
        <el-table-column label="技能">
          <template #default="{ row }">{{ (row.skills || []).join(', ') }}</template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="90" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="createdAt" label="入库时间" width="180" />
      </el-table>
      <div class="pager">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="total"
          :page-size="pageSize"
          :current-page="page"
          @current-change="(p:number) => { page = p; load() }"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/utils/http'

const router = useRouter()
const items = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const loading = ref(false)
const keyword = ref('')
const skill = ref('')
const status = ref<string | undefined>()
const source = ref<string | undefined>()
const yearsMin = ref<number | undefined>()

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/resumes', {
      params: {
        page: page.value,
        pageSize,
        keyword: keyword.value || undefined,
        skill: skill.value || undefined,
        status: status.value || undefined,
        source: source.value || undefined,
        yearsMin: yearsMin.value ?? undefined,
      },
    })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

function goDetail(row: any) {
  router.push(`/resumes/${row.id}`)
}

onMounted(load)
</script>

<style scoped>
.filters { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
