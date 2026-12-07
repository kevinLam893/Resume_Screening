<template>
  <div class="chat-layout">
    <aside class="sessions card-panel">
      <div class="session-top">
        <strong>会话</strong>
        <el-button size="small" type="primary" @click="createSession">新建</el-button>
      </div>
      <div
        v-for="s in sessions"
        :key="s.id"
        class="session-item"
        :class="{ active: s.id === activeId }"
        @click="selectSession(s.id)"
      >
        {{ s.title }}
      </div>
    </aside>

    <section class="main card-panel">
      <p class="eyebrow">Chat Search</p>
      <h2 class="page-title">AI 对话检索</h2>
      <p class="trust-note">AI 仅辅助筛选，录用由 HR 确认 · 匹配分非录用结论</p>

      <div class="messages" ref="boxRef">
        <div v-for="m in messages" :key="m.id" class="row" :class="m.role">
          <div v-if="m.role === 'user'" class="chat-bubble-user">
            <div style="white-space: pre-wrap">{{ m.content }}</div>
          </div>

          <div v-else class="assistant-block">
            <div v-if="m._progress" class="query-progress" role="status">
              <div class="query-progress__head">
                <span class="query-progress__pulse" />
                <strong>{{ progressDone ? '查询完成' : '正在查询' }}</strong>
                <span class="query-progress__step-count">
                  {{ progressDone ? `已完成 ${SEARCH_STEPS.length} 步` : `第 ${progressStep + 1} / ${SEARCH_STEPS.length} 步` }}
                </span>
              </div>
              <ol class="query-progress__steps">
                <li
                  v-for="(step, idx) in SEARCH_STEPS"
                  :key="step.label"
                  class="query-step"
                  :class="{ 'is-active': !progressDone && idx === progressStep, 'is-done': progressDone || idx < progressStep }"
                >
                  <span class="query-step__mark" />
                  <div>
                    <div class="query-step__label">{{ step.label }}</div>
                    <div class="query-step__detail">{{ step.detail }}</div>
                  </div>
                </li>
              </ol>
            </div>

            <template v-else>
              <div v-if="m.criteria" class="criteria-echo">
                <div class="criteria-echo__title">已理解筛选条件</div>
                <div class="criteria-echo__chips">
                  <span v-for="chip in criteriaChips(m.criteria)" :key="chip" class="echo-chip">{{ chip }}</span>
                </div>
              </div>

              <div class="chat-bubble-assistant">
                <div style="white-space: pre-wrap">{{ m.content }}</div>
              </div>

              <div v-if="m.matches?.length" class="match-stack">
                <article v-for="hit in m.matches" :key="hit.resumeId" class="person-card">
                  <div class="person-card-head">
                    <div>
                      <h3>{{ hit.name || '未知候选人' }}</h3>
                      <div class="meta">
                        <span v-if="hit.yearsExperience != null">{{ hit.yearsExperience }} 年</span>
                        <span class="score">匹配分 {{ hit.score }}</span>
                      </div>
                    </div>
                    <span v-if="hit.rank" class="rank-badge">Top {{ hit.rank }}</span>
                  </div>

                  <div v-if="(hit.hits?.length || hit.misses?.length)" class="fit-flags">
                    <span v-for="h in hit.hits || []" :key="'h-' + h" class="fit-flag hit">命中 · {{ h }}</span>
                    <span v-for="x in hit.misses || []" :key="'m-' + x" class="fit-flag miss">未命中 · {{ x }}</span>
                  </div>

                  <div v-if="hit.skills?.length" class="tags">
                    <el-tag v-for="s in hit.skills.slice(0, 6)" :key="s" size="small" effect="plain">{{ s }}</el-tag>
                  </div>

                  <div v-if="hit.highlights?.length" class="highlight-block">
                    <div class="highlight-title">亮点</div>
                    <ul class="highlights">
                      <li v-for="(line, i) in hit.highlights" :key="i">{{ line }}</li>
                    </ul>
                  </div>
                  <p v-else-if="hit.reason" class="reason">{{ hit.reason }}</p>

                  <div class="person-card-foot">
                    <span class="note">排序：硬条件命中 > 少未命中 > 语义相关 > 年限</span>
                    <el-button size="small" @click="$router.push(`/resumes/${hit.resumeId}`)">查看详情</el-button>
                  </div>
                </article>
              </div>
            </template>
          </div>
        </div>
      </div>

      <div v-if="followUps.length" class="followup-chips">
        <span class="chips-label">继续追问</span>
        <button
          v-for="chip in followUps"
          :key="chip.label"
          type="button"
          class="chip-btn"
          :disabled="sending"
          @click="sendText(chip.text)"
        >
          {{ chip.label }}
        </button>
      </div>

      <div class="composer">
        <el-input
          v-model="input"
          type="textarea"
          :rows="2"
          :disabled="sending"
          placeholder="例如：找 5 年以上 Java 后端；输入「你好」可看拒闲聊"
          @keydown.enter.exact.prevent="send"
        />
        <el-button type="primary" :loading="sending" :disabled="!activeId || sending" @click="send">
          {{ sending ? '查询中…' : '发送' }}
        </el-button>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import http from '@/utils/http'
import type { ChatCriteria, ChatFollowUp, ChatMessage, ChatSession } from '@/types/chat'

const SEARCH_STEPS = [
  { label: '解析筛选意图', detail: '识别年限、技能与业务偏好' },
  { label: '混合检索候选人', detail: '向量召回 + 关键词过滤' },
  { label: '硬条件过滤', detail: '核对经验年限与主技能命中' },
  { label: '权重排序与亮点', detail: '硬条件 > 语义相关 > 附加亮点' },
]

const sessions = ref<ChatSession[]>([])
const messages = ref<ChatMessage[]>([])
const activeId = ref<number | null>(null)
const input = ref('')
const sending = ref(false)
const boxRef = ref<HTMLElement | null>(null)
const progressStep = ref(0)
const progressDone = ref(false)
let progressTimer: number | undefined

const followUps = computed<ChatFollowUp[]>(() => {
  for (let i = messages.value.length - 1; i >= 0; i -= 1) {
    const m = messages.value[i]
    if (m.role === 'assistant' && !m._progress && m.followUps?.length) return m.followUps
  }
  return []
})

function criteriaChips(criteria: ChatCriteria): string[] {
  const chips: string[] = []
  if (criteria.yearsMin != null) chips.push(`≥${criteria.yearsMin} 年`)
  ;(criteria.skills || []).forEach((s) => chips.push(s))
  if (criteria.education) chips.push(String(criteria.education))
  ;(criteria.keywords || []).forEach((k) => chips.push(k))
  if (!chips.length) chips.push('未识别到明确硬条件，按语义相关排序')
  return chips
}

async function scrollBottom() {
  await nextTick()
  if (boxRef.value) boxRef.value.scrollTop = boxRef.value.scrollHeight
}

function startProgress() {
  progressStep.value = 0
  progressDone.value = false
  const id = Date.now()
  messages.value.push({
    id,
    role: 'assistant',
    content: '',
    _progress: true,
  })
  const delays = [480, 620, 540, 700]
  let i = 0
  const tick = () => {
    if (i >= SEARCH_STEPS.length) {
      progressDone.value = true
      return
    }
    progressStep.value = i
    const wait = delays[i] ?? 500
    i += 1
    progressTimer = window.setTimeout(tick, wait)
  }
  progressTimer = window.setTimeout(tick, 160)
  return id
}

function stopProgress(progressId: number) {
  if (progressTimer) window.clearTimeout(progressTimer)
  progressTimer = undefined
  messages.value = messages.value.filter((m) => m.id !== progressId)
}

async function loadSessions() {
  const { data } = await http.get('/chat/sessions')
  sessions.value = data
  if (!activeId.value && data.length) {
    await selectSession(data[0].id)
  }
}

async function createSession() {
  const { data } = await http.post('/chat/sessions')
  sessions.value.unshift(data)
  await selectSession(data.id)
}

async function selectSession(id: number) {
  activeId.value = id
  const { data } = await http.get(`/chat/sessions/${id}/messages`)
  messages.value = data
  await scrollBottom()
}

async function sendText(text: string) {
  if (!activeId.value || !text.trim() || sending.value) return
  sending.value = true
  const content = text.trim()
  input.value = ''
  messages.value.push({ id: Date.now(), role: 'user', content })
  await scrollBottom()
  const progressId = startProgress()
  await scrollBottom()
  try {
    const { data } = await http.post(`/chat/sessions/${activeId.value}/messages`, { content })
    stopProgress(progressId)
    messages.value.push(data)
    await loadSessions()
  } catch (err) {
    stopProgress(progressId)
    throw err
  } finally {
    sending.value = false
    await scrollBottom()
  }
}

async function send() {
  await sendText(input.value)
}

onMounted(loadSessions)
onUnmounted(() => {
  if (progressTimer) window.clearTimeout(progressTimer)
})
</script>

<style scoped>
.chat-layout { display: grid; grid-template-columns: 240px 1fr; gap: 12px; height: calc(100vh - 120px); }
.sessions { overflow: auto; }
.session-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.session-item {
  padding: 10px;
  border-radius: 8px;
  cursor: pointer;
  color: var(--muted);
}
.session-item.active, .session-item:hover { background: var(--accent-soft); color: var(--ink); }
.main { display: flex; flex-direction: column; min-height: 0; }
.trust-note { margin: -8px 0 10px; font-size: 12px; color: var(--muted); }
.messages { flex: 1; overflow: auto; display: flex; flex-direction: column; gap: 12px; padding: 8px 0; }
.row { display: flex; }
.row.user { justify-content: flex-end; }
.row.assistant { justify-content: flex-start; }
.assistant-block { max-width: 100%; width: min(720px, 100%); display: grid; gap: 10px; }
.composer { display: grid; grid-template-columns: 1fr auto; gap: 10px; align-items: end; }

.criteria-echo {
  background: linear-gradient(120deg, #ecfeff, #f8fafc);
  border: 1px solid #99f6e4;
  border-radius: 12px;
  padding: 10px 12px;
}
.criteria-echo__title { font-size: 13px; font-weight: 600; color: #0f766e; margin-bottom: 8px; }
.criteria-echo__chips { display: flex; flex-wrap: wrap; gap: 6px; }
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

.match-stack { display: grid; gap: 10px; }
.person-card {
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.92), rgba(255, 255, 255, 0.6));
  border: 1px solid rgba(255, 255, 255, 0.7);
  border-radius: 18px;
  padding: 14px;
  box-shadow: var(--shadow);
}
.person-card-head { display: flex; justify-content: space-between; gap: 10px; margin-bottom: 8px; }
.person-card-head h3 { margin: 0 0 4px; font-size: 18px; }
.meta { display: flex; flex-wrap: wrap; gap: 8px; color: var(--muted); font-size: 13px; }
.rank-badge {
  font-size: 12px;
  font-weight: 700;
  color: #042f2e;
  background: linear-gradient(120deg, #5eead4, #67e8f9, #fde68a);
  border-radius: 999px;
  padding: 4px 10px;
  white-space: nowrap;
}
.fit-flags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.fit-flag { font-size: 12px; font-weight: 600; padding: 2px 8px; border-radius: 8px; }
.fit-flag.hit { color: #065f46; background: #d1fae5; }
.fit-flag.miss { color: #9a3412; background: #ffedd5; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.highlight-block { margin-top: 4px; }
.highlight-title {
  font-size: 12px;
  font-weight: 700;
  color: #0f766e;
  margin-bottom: 4px;
}
.highlights { margin: 0; padding-left: 18px; color: var(--ink); }
.highlights li { margin: 4px 0; }
.reason { margin: 0; color: var(--muted); font-size: 13px; }
.person-card-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-top: 12px;
}
.note { font-size: 12px; color: var(--muted); }

.followup-chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin: 0 0 10px;
}
.chips-label { font-size: 12px; color: var(--muted); }
.chip-btn {
  appearance: none;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--ink);
  border-radius: 999px;
  padding: 6px 12px;
  font: inherit;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.chip-btn:hover:not(:disabled) { background: var(--accent-soft); border-color: #5eead4; }
.chip-btn:disabled { opacity: 0.55; cursor: wait; }

.query-progress {
  background: #f8fafc;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 12px 14px;
  max-width: 420px;
}
.query-progress__head { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.query-progress__step-count { margin-left: auto; font-size: 12px; color: var(--muted); }
.query-progress__pulse {
  width: 10px; height: 10px; border-radius: 50%; background: #14b8a6;
  box-shadow: 0 0 0 0 rgba(20, 184, 166, 0.5);
  animation: queryPulse 1.2s ease-out infinite;
}
.query-progress__steps { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.query-step {
  display: grid;
  grid-template-columns: 16px 1fr;
  gap: 8px;
  opacity: 0.35;
}
.query-step.is-active, .query-step.is-done { opacity: 1; }
.query-step__mark {
  width: 12px; height: 12px; margin-top: 3px; border-radius: 50%;
  border: 2px solid #99f6e4; background: transparent;
}
.query-step.is-active .query-step__mark { border-color: #0d9488; background: #14b8a6; }
.query-step.is-done .query-step__mark { border-color: #0f766e; background: #0d9488; }
.query-step__label { font-size: 13px; font-weight: 600; }
.query-step__detail { font-size: 12px; color: var(--muted); }

@keyframes queryPulse {
  0% { box-shadow: 0 0 0 0 rgba(20, 184, 166, 0.5); }
  70% { box-shadow: 0 0 0 10px rgba(20, 184, 166, 0); }
  100% { box-shadow: 0 0 0 0 rgba(20, 184, 166, 0); }
}

@media (max-width: 900px) { .chat-layout { grid-template-columns: 1fr; height: auto; } }
</style>
