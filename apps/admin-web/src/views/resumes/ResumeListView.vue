<template>
  <div>
    <div class="page-head">
      <div>
        <p class="eyebrow">Resume Library</p>
        <h2 class="page-title">简历列表</h2>
      </div>
      <div class="page-actions">
        <el-radio-group v-model="viewMode" size="small">
          <el-radio-button value="cards">卡片</el-radio-button>
          <el-radio-button value="list">列表</el-radio-button>
        </el-radio-group>
        <el-button type="primary" @click="$router.push('/ingest')">导入简历</el-button>
      </div>
    </div>

    <div class="card-panel filters">
      <el-input v-model="keyword" placeholder="关键词：姓名 / 技能" clearable style="width: 200px" />
      <el-input v-model="skill" placeholder="技能" clearable style="width: 140px" />
      <el-input-number v-model="yearsMin" :min="0" :max="50" placeholder="最低年限" controls-position="right" />
      <el-select v-model="status" clearable placeholder="状态" style="width: 140px">
        <el-option label="已入库" value="indexed" />
        <el-option label="失败" value="failed" />
        <el-option label="待处理" value="pending" />
        <el-option label="已归档" value="archived" />
      </el-select>
      <el-select v-model="source" clearable placeholder="来源" style="width: 140px">
        <el-option label="人工上传" value="upload" />
        <el-option label="网页抓取" value="url" />
        <el-option label="邮箱" value="email" />
      </el-select>
      <el-button type="primary" @click="search">查询</el-button>
      <el-button @click="resetFilters" :disabled="!hasFilters">清空筛选</el-button>
    </div>

    <div class="card-panel result-summary">
      <div class="result-summary__row">
        <strong>{{ hasFilters ? '当前筛选结果' : '全部简历' }}</strong>
        <span class="result-summary__count">共 {{ total }} 人 · 库内 {{ libraryTotal }} 人</span>
      </div>
      <div v-if="filterChips.length" class="result-summary__chips">
        <span v-for="chip in filterChips" :key="chip" class="echo-chip">{{ chip }}</span>
      </div>
      <p v-else class="hint">未设置筛选条件，显示全部样本。</p>
    </div>

    <div v-if="!loading && items.length === 0" class="card-panel empty-state">
      <h3>没有符合条件的简历</h3>
      <p>当前筛选可能过严。可以试试：</p>
      <div class="empty-actions">
        <el-button v-if="yearsMin != null" @click="relaxYears">放宽年限</el-button>
        <el-button v-if="keyword" @click="keyword = ''; search()">去掉关键词</el-button>
        <el-button v-if="skill" @click="skill = ''; search()">去掉技能</el-button>
        <el-button v-if="status" @click="status = undefined; search()">查看全部状态</el-button>
        <el-button v-if="source" @click="source = undefined; search()">查看全部来源</el-button>
        <el-button type="primary" @click="resetFilters">清空全部筛选</el-button>
      </div>
    </div>

    <template v-else>
      <div v-if="viewMode === 'cards'" class="card-grid" v-loading="loading">
        <article v-for="row in items" :key="row.id" class="resume-card" @click="goDetail(row)">
          <div class="meta">
            <el-tag size="small">{{ statusLabel(row.status) }}</el-tag>
            <el-tag size="small" type="info">{{ sourceLabel(row.source) }}</el-tag>
          </div>
          <h3>{{ row.name || '未命名' }}</h3>
          <div class="meta">
            <span v-if="row.yearsExperience != null">{{ row.yearsExperience }} 年经验</span>
            <span v-if="row.education">{{ row.education }}</span>
          </div>
          <div class="tags">
            <el-tag v-for="s in (row.skills || []).slice(0, 5)" :key="s" size="small" effect="plain">{{ s }}</el-tag>
          </div>
          <p class="summary">{{ row.summary || '暂无摘要' }}</p>
          <div class="card-actions">
            <el-button size="small" @click.stop="goDetail(row)">查看详情</el-button>
          </div>
        </article>
      </div>

      <div v-else class="card-panel" style="margin-top: 12px" v-loading="loading">
        <el-table :data="items" @row-click="goDetail">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="姓名" width="120" />
          <el-table-column prop="yearsExperience" label="年限" width="90" />
          <el-table-column label="技能">
            <template #default="{ row }">{{ (row.skills || []).join('、') }}</template>
          </el-table-column>
          <el-table-column label="来源" width="100">
            <template #default="{ row }">{{ sourceLabel(row.source) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">{{ statusLabel(row.status) }}</template>
          </el-table-column>
          <el-table-column prop="createdAt" label="入库时间" width="180" />
        </el-table>
      </div>

      <div class="pager">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="total"
          :page-size="pageSize"
          :current-page="page"
          @current-change="(p: number) => { page = p; load() }"
        />
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/utils/http'

const STATUS_LABEL: Record<string, string> = {
  pending: '待处理',
  parsing: '解析中',
  indexed: '已入库',
  failed: '失败',
  archived: '已归档',
}

const SOURCE_LABEL: Record<string, string> = {
  upload: '人工上传',
  url: '网页抓取',
  email: '邮箱',
}

const router = useRouter()
const items = ref<any[]>([])
const total = ref(0)
const libraryTotal = ref(0)
const page = ref(1)
const pageSize = 20
const loading = ref(false)
const keyword = ref('')
const skill = ref('')
const status = ref<string | undefined>()
const source = ref<string | undefined>()
const yearsMin = ref<number | undefined>()
const viewMode = ref<'cards' | 'list'>('cards')

const hasFilters = computed(
  () =>
    Boolean(keyword.value || skill.value || status.value || source.value || yearsMin.value != null),
)

const filterChips = computed(() => {
  const chips: string[] = []
  if (keyword.value) chips.push(`关键词「${keyword.value}」`)
  if (skill.value) chips.push(`技能「${skill.value}」`)
  if (yearsMin.value != null) chips.push(`≥${yearsMin.value} 年`)
  if (source.value) chips.push(`来源：${sourceLabel(source.value)}`)
  if (status.value) chips.push(`状态：${statusLabel(status.value)}`)
  return chips
})

function statusLabel(v?: string) {
  return (v && STATUS_LABEL[v]) || v || '-'
}

function sourceLabel(v?: string) {
  return (v && SOURCE_LABEL[v]) || v || '-'
}

async function loadLibraryTotal() {
  const { data } = await http.get('/resumes', { params: { page: 1, pageSize: 1 } })
  libraryTotal.value = data.total
}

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
    if (!hasFilters.value) libraryTotal.value = data.total
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function resetFilters() {
  keyword.value = ''
  skill.value = ''
  status.value = undefined
  source.value = undefined
  yearsMin.value = undefined
  search()
}

function relaxYears() {
  yearsMin.value = undefined
  search()
}

function goDetail(row: any) {
  router.push(`/resumes/${row.id}`)
}

onMounted(async () => {
  await loadLibraryTotal()
  await load()
})
</script>

<style scoped>
.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.page-title { margin-bottom: 0; }
.page-actions { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.filters { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.result-summary { margin-top: 12px; }
.result-summary__row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  align-items: baseline;
}
.result-summary__count { font-size: 13px; font-weight: 600; color: #0f766e; }
.result-summary__chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.echo-chip {
  display: inline-flex;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  color: #164e63;
  background: #cffafe;
  border: 1px solid #67e8f9;
}
.hint { margin: 6px 0 0; color: var(--muted); font-size: 12px; }
.empty-state { margin-top: 12px; text-align: center; padding: 36px 16px; }
.empty-state h3 { margin: 0 0 8px; }
.empty-state p { margin: 0 0 14px; color: var(--muted); }
.empty-actions { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
.card-grid {
  margin-top: 12px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
  min-height: 120px;
}
.resume-card {
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.9), rgba(255, 255, 255, 0.58));
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 18px;
  padding: 14px;
  cursor: pointer;
  box-shadow: var(--shadow);
  backdrop-filter: blur(10px);
  transition: box-shadow 0.15s ease, transform 0.15s ease;
}
.resume-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 36px rgba(15, 28, 36, 0.16);
}
.resume-card h3 { margin: 8px 0 6px; font-size: 18px; }
.meta { display: flex; flex-wrap: wrap; gap: 6px; color: var(--muted); font-size: 12px; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; }
.summary {
  margin: 0;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.5;
  min-height: 40px;
}
.card-actions { margin-top: 12px; }
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
