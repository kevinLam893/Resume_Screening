<template>
  <div>
    <h2 class="page-title">导入简历</h2>
    <el-tabs v-model="tab">
      <el-tab-pane label="人工上传" name="upload">
        <div class="card-panel">
          <el-upload drag :http-request="doUpload" :show-file-list="false" accept=".pdf,.doc,.docx,.txt">
            <div class="el-upload__text">拖拽或点击上传 PDF / Word / TXT</div>
          </el-upload>
          <p v-if="uploadResult" class="result">任务 #{{ uploadResult.id }} — {{ uploadResult.status }}</p>
        </div>
      </el-tab-pane>

      <el-tab-pane label="URL 抓取" name="url">
        <div class="card-panel">
          <el-form label-width="100px" style="max-width: 640px">
            <el-form-item label="简历 URL">
              <el-input v-model="url" placeholder="https://..." />
            </el-form-item>
            <el-form-item label="来源类型">
              <el-select v-model="sourceType" style="width: 220px">
                <el-option label="通用页面" value="generic" />
                <el-option label="Boss 直聘" value="boss" />
                <el-option label="智联招聘" value="zhilian" />
              </el-select>
            </el-form-item>
            <el-button type="primary" :loading="urlLoading" @click="doUrl">开始抓取入库</el-button>
          </el-form>
          <p v-if="urlResult" class="result">
            任务 #{{ urlResult.id }} — {{ urlResult.status }}
            <span v-if="urlResult.errorMessage">（{{ urlResult.errorMessage }}）</span>
          </p>
        </div>
      </el-tab-pane>

      <el-tab-pane label="邮箱同步" name="email">
        <div class="card-panel">
          <p>从配置的 IMAP 邮箱拉取未读附件（需 admin，并在后端 `.env` 配置 IMAP_*）。</p>
          <el-button type="primary" :loading="emailLoading" :disabled="!auth.isAdmin" @click="doEmail">
            立即同步
          </el-button>
          <pre v-if="emailResult" class="result">{{ emailResult }}</pre>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { UploadRequestOptions } from 'element-plus'
import { ElMessage } from 'element-plus'
import http from '@/utils/http'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const tab = ref('upload')
const uploadResult = ref<any>(null)
const url = ref('')
const sourceType = ref('generic')
const urlLoading = ref(false)
const urlResult = ref<any>(null)
const emailLoading = ref(false)
const emailResult = ref('')

async function doUpload(opt: UploadRequestOptions) {
  const form = new FormData()
  form.append('file', opt.file)
  const { data } = await http.post('/ingest/upload', form)
  uploadResult.value = data
  ElMessage.success(`上传完成：${data.status}`)
}

async function doUrl() {
  if (!url.value) return
  urlLoading.value = true
  try {
    const { data } = await http.post('/ingest/url', { url: url.value, sourceType: sourceType.value })
    urlResult.value = data
    ElMessage.success(`URL 任务：${data.status}`)
  } finally {
    urlLoading.value = false
  }
}

async function doEmail() {
  emailLoading.value = true
  try {
    const { data } = await http.post('/ingest/email/sync')
    emailResult.value = JSON.stringify(data, null, 2)
    ElMessage.success('邮箱同步完成')
  } finally {
    emailLoading.value = false
  }
}
</script>

<style scoped>
.result { margin-top: 12px; color: var(--muted); white-space: pre-wrap; }
</style>
