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
      <h2 class="page-title">AI 对话检索</h2>
      <div class="messages" ref="boxRef">
        <div v-for="m in messages" :key="m.id" class="row" :class="m.role">
          <div :class="m.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-assistant'">
            <div style="white-space: pre-wrap">{{ m.content }}</div>
            <div v-if="m.matches?.length" class="matches">
              <el-tag
                v-for="hit in m.matches"
                :key="hit.resumeId"
                class="tag"
                @click="$router.push(`/resumes/${hit.resumeId}`)"
              >
                #{{ hit.resumeId }} {{ hit.name || '未知' }} ({{ hit.score }})
              </el-tag>
            </div>
          </div>
        </div>
      </div>
      <div class="composer">
        <el-input
          v-model="input"
          type="textarea"
          :rows="2"
          placeholder="例如：找5年以上Java后端简历"
          @keydown.enter.exact.prevent="send"
        />
        <el-button type="primary" :loading="sending" :disabled="!activeId" @click="send">发送</el-button>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import http from '@/utils/http'

const sessions = ref<any[]>([])
const messages = ref<any[]>([])
const activeId = ref<number | null>(null)
const input = ref('')
const sending = ref(false)
const boxRef = ref<HTMLElement | null>(null)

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
  await nextTick()
  if (boxRef.value) boxRef.value.scrollTop = boxRef.value.scrollHeight
}

async function send() {
  if (!activeId.value || !input.value.trim()) return
  sending.value = true
  const content = input.value.trim()
  input.value = ''
  messages.value.push({ id: Date.now(), role: 'user', content })
  try {
    const { data } = await http.post(`/chat/sessions/${activeId.value}/messages`, { content })
    messages.value.push(data)
    await loadSessions()
  } finally {
    sending.value = false
    await nextTick()
    if (boxRef.value) boxRef.value.scrollTop = boxRef.value.scrollHeight
  }
}

onMounted(loadSessions)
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
.messages { flex: 1; overflow: auto; display: flex; flex-direction: column; gap: 10px; padding: 8px 0; }
.row { display: flex; }
.row.user { justify-content: flex-end; }
.composer { display: grid; grid-template-columns: 1fr auto; gap: 10px; align-items: end; }
.matches { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px; }
.tag { cursor: pointer; }
@media (max-width: 900px) { .chat-layout { grid-template-columns: 1fr; height: auto; } }
</style>
