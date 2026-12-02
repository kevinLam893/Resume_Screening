<template>
  <div v-loading="loading">
    <div class="top">
      <h2 class="page-title">简历详情 #{{ resume?.id }}</h2>
      <div>
        <el-button @click="$router.back()">返回</el-button>
        <el-button type="primary" :loading="reindexing" @click="reindex">重新索引</el-button>
        <el-button type="danger" @click="remove">删除</el-button>
      </div>
    </div>

    <div class="grid" v-if="resume">
      <div class="card-panel">
        <h3>结构化信息</h3>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="姓名">{{ resume.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ resume.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="电话">{{ resume.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="年限">{{ resume.yearsExperience ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="学历">{{ resume.education || '-' }}</el-descriptions-item>
          <el-descriptions-item label="技能">{{ (resume.skills || []).join(', ') || '-' }}</el-descriptions-item>
          <el-descriptions-item label="来源">{{ resume.source }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ resume.status }}</el-descriptions-item>
          <el-descriptions-item label="URL">{{ resume.sourceUrl || '-' }}</el-descriptions-item>
        </el-descriptions>
        <el-form style="margin-top: 16px" label-width="60px">
          <el-form-item label="备注">
            <el-input v-model="notes" type="textarea" rows="3" />
          </el-form-item>
          <el-form-item label="标签">
            <el-select v-model="tags" multiple filterable allow-create style="width: 100%" />
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="status" style="width: 160px">
              <el-option label="indexed" value="indexed" />
              <el-option label="archived" value="archived" />
              <el-option label="failed" value="failed" />
            </el-select>
          </el-form-item>
          <el-button type="primary" @click="save">保存</el-button>
        </el-form>
      </div>
      <div class="card-panel">
        <h3>原文 / 摘要</h3>
        <p class="summary">{{ resume.summary }}</p>
        <el-input type="textarea" :rows="22" :model-value="resume.rawText || ''" readonly />
        <p v-if="resume.parseError" class="err">解析错误：{{ resume.parseError }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/utils/http'

const route = useRoute()
const router = useRouter()
const resume = ref<any>(null)
const loading = ref(false)
const reindexing = ref(false)
const notes = ref('')
const tags = ref<string[]>([])
const status = ref('indexed')

async function load() {
  loading.value = true
  try {
    const { data } = await http.get(`/resumes/${route.params.id}`)
    resume.value = data
    notes.value = data.notes || ''
    tags.value = data.tags || []
    status.value = data.status
  } finally {
    loading.value = false
  }
}

async function save() {
  const { data } = await http.patch(`/resumes/${route.params.id}`, {
    notes: notes.value,
    tags: tags.value,
    status: status.value,
  })
  resume.value = data
  ElMessage.success('已保存')
}

async function reindex() {
  reindexing.value = true
  try {
    const { data } = await http.post(`/resumes/${route.params.id}/reindex`)
    resume.value = data
    ElMessage.success('重新索引完成')
  } finally {
    reindexing.value = false
  }
}

async function remove() {
  await ElMessageBox.confirm('确认删除该简历？', '提示')
  await http.delete(`/resumes/${route.params.id}`)
  ElMessage.success('已删除')
  router.push('/resumes')
}

onMounted(load)
</script>

<style scoped>
.top { display: flex; justify-content: space-between; align-items: center; }
.grid { display: grid; grid-template-columns: 1fr 1.2fr; gap: 12px; }
.summary { color: var(--muted); }
.err { color: #b91c1c; }
@media (max-width: 960px) { .grid { grid-template-columns: 1fr; } }
</style>
