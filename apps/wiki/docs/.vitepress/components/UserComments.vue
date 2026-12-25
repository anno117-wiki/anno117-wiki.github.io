<template>
  <div id="comments" class="user-comments">
    <h2 class="uc-heading">コメント</h2>

    <p class="uc-intro">
      このページは皆様からの情報提供・検証結果を募集しています。誤りの指摘や追加情報も歓迎です。
    </p>

    <!-- コメント一覧 -->
    <p v-if="loading" class="uc-status">読み込み中...</p>
    <p v-else-if="fetchError" class="uc-status uc-error">{{ fetchError }}</p>
    <p v-else-if="comments.length === 0" class="uc-status">まだコメントはありません</p>
    <div v-else class="uc-list">
      <div v-for="c in comments" :key="c.id" class="uc-entry">
        <div class="uc-meta">
          <span class="uc-author">{{ c.name }}</span>
          <span class="uc-badge" :class="c.type">{{ TYPE_LABEL[c.type] ?? c.type }}</span>
          <span class="uc-date">{{ c.createdAt.slice(0, 10) }}</span>
        </div>
        <p class="uc-body"><template v-for="(s, i) in splitLinks(c.body)" :key="i"><a v-if="s.url" :href="s.url" target="_blank" rel="noopener noreferrer">{{ s.text }}</a><template v-else>{{ s.text }}</template></template></p>
        <button v-if="replyingTo !== c.number" type="button" class="uc-reply-toggle" @click="openReply(c.number)">
          返信する
        </button>
        <form v-else class="uc-reply-form" @submit.prevent="submitReply(c.number)">
          <label class="uc-label">
            名前 <span class="uc-required">*</span>
            <input v-model="replyForm.name" class="uc-input" type="text" required maxlength="100" placeholder="名前を入力" />
          </label>
          <label class="uc-label">
            返信 <span class="uc-required">*</span>
            <textarea v-model="replyForm.body" class="uc-textarea" required maxlength="2000" rows="3" placeholder="返信を入力" />
          </label>
          <p v-if="replyError" class="uc-status uc-error">{{ replyError }}</p>
          <div class="uc-reply-buttons">
            <button class="uc-submit" type="submit" :disabled="replySubmitting">
              {{ replySubmitting ? '送信中...' : '返信を送る' }}
            </button>
            <button type="button" class="uc-reply-cancel" @click="closeReply">やめる</button>
          </div>
        </form>
        <div v-if="c.replies && c.replies.length > 0" class="uc-replies">
          <div v-for="r in c.replies" :key="r.id" class="uc-reply">
            <div class="uc-reply-meta">
              <span class="uc-reply-author">{{ r.author }}</span>
              <span class="uc-date">{{ r.createdAt.slice(0, 10) }}</span>
            </div>
            <p class="uc-body"><template v-for="(s, i) in splitLinks(r.body)" :key="i"><a v-if="s.url" :href="s.url" target="_blank" rel="noopener noreferrer">{{ s.text }}</a><template v-else>{{ s.text }}</template></template></p>
          </div>
        </div>
      </div>
    </div>

    <!-- 投稿フォーム -->
    <form class="uc-form" @submit.prevent="submit">
      <h3 class="uc-form-title">コメントを投稿する</h3>

      <label class="uc-label">
        名前 <span class="uc-required">*</span>
        <input v-model="form.name" class="uc-input" type="text" required maxlength="100" placeholder="名前を入力" />
      </label>

      <label class="uc-label">
        種別
        <select v-model="form.type" class="uc-select">
          <option value="comment">コメント</option>
          <option value="report">誤り報告</option>
          <option value="bug">バグ報告</option>
        </select>
      </label>

      <label class="uc-label">
        本文 <span class="uc-required">*</span>
        <textarea v-model="form.body" class="uc-textarea" required maxlength="2000" rows="4" placeholder="本文を入力" />
      </label>

      <p v-if="submitError" class="uc-status uc-error">{{ submitError }}</p>
      <p v-if="submitSuccess" class="uc-status uc-success">投稿しました。ご協力ありがとうございます。</p>

      <button class="uc-submit" type="submit" :disabled="submitting">
        {{ submitting ? '送信中...' : '投稿する' }}
      </button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useData } from 'vitepress'
import { splitLinks } from './splitLinks'

const WORKER_URL = import.meta.env.VITE_WORKER_URL as string

const FAILED_MESSAGE = '送信に失敗しました。しばらくしてからもう一度お試しください。'

const TYPE_LABEL: Record<string, string> = {
  comment: 'コメント',
  report: '誤り報告',
  bug: 'バグ報告',
}

interface Reply {
  id: number
  author: string
  body: string
  createdAt: string
}

interface Comment {
  id: number
  number: number
  page: string
  name: string
  type: string
  body: string
  createdAt: string
  replies: Reply[]
}

const { page } = useData()

const comments = ref<Comment[]>([])
const loading = ref(false)
const fetchError = ref('')

const form = ref({ name: '', type: 'comment' as 'comment' | 'report' | 'bug', body: '' })
const submitting = ref(false)
const submitError = ref('')
const submitSuccess = ref(false)

// 返信フォームは、開いている1件だけ（コメントのIssue番号で持つ）
const replyingTo = ref<number | null>(null)
const replyForm = ref({ name: '', body: '' })
const replySubmitting = ref(false)
const replyError = ref('')

let currentAbort: AbortController | null = null

async function fetchComments() {
  currentAbort?.abort()
  currentAbort = new AbortController()
  const signal = currentAbort.signal

  loading.value = true
  fetchError.value = ''
  try {
    const url = `${WORKER_URL}/comments?page=${encodeURIComponent(page.value.relativePath)}`
    const res = await fetch(url, { signal })
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    comments.value = await res.json()
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') return
    fetchError.value = 'コメントの取得に失敗しました。'
  } finally {
    loading.value = false
  }
}

async function submit() {
  submitting.value = true
  submitError.value = ''
  submitSuccess.value = false
  try {
    const res = await fetch(`${WORKER_URL}/comment`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        page: page.value.relativePath,
        name: form.value.name,
        type: form.value.type,
        body: form.value.body,
      }),
    })
    if (!res.ok) {
      // 上限超過や入力の誤りなど、Worker側の理由をそのまま見せる
      const data = await res.json().catch(() => ({}))
      submitError.value = data.error ?? FAILED_MESSAGE
      return
    }
    form.value = { name: '', type: 'comment', body: '' }
    submitSuccess.value = true
    await fetchComments()
  } catch (e) {
    submitError.value = FAILED_MESSAGE
  } finally {
    submitting.value = false
  }
}

function openReply(number: number) {
  replyingTo.value = number
  replyError.value = ''
}

function closeReply() {
  replyingTo.value = null
  replyError.value = ''
}

async function submitReply(number: number) {
  replySubmitting.value = true
  replyError.value = ''
  try {
    const res = await fetch(`${WORKER_URL}/reply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ number, name: replyForm.value.name, body: replyForm.value.body }),
    })
    if (!res.ok) {
      // 上限超過や名前の制限など、Worker側の理由をそのまま見せる
      const data = await res.json().catch(() => ({}))
      replyError.value = data.error ?? FAILED_MESSAGE
      return
    }
    replyForm.value = { name: replyForm.value.name, body: '' }
    closeReply()
    await fetchComments()
  } catch (e) {
    replyError.value = FAILED_MESSAGE
  } finally {
    replySubmitting.value = false
  }
}

onMounted(fetchComments)
watch(() => page.value.relativePath, fetchComments)
</script>

<style scoped>
.user-comments {
  margin-top: 2rem;
}

.uc-heading {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--vp-c-divider);
}

.uc-intro {
  font-size: 13px;
  color: var(--vp-c-text-2);
  line-height: 1.6;
  margin: 0 0 16px;
  padding: 10px 12px;
  background: var(--vp-c-bg-soft);
  border-radius: 6px;
}

.uc-status {
  font-size: 14px;
  color: var(--vp-c-text-2);
  margin: 8px 0;
}
.uc-error { color: #c0392b; }
.uc-success { color: #27ae60; }

.uc-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.uc-entry {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 0;
  border-bottom: 1px solid var(--vp-c-divider);
}

.uc-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.uc-author {
  font-size: 13px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.uc-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
}
.uc-badge.comment {
  background: var(--anno-badge-blue-bg);
  color: var(--anno-badge-blue-text);
}
.uc-badge.report {
  background: #fef9e8;
  color: #6b4a1a;
}
.uc-badge.bug {
  background: var(--anno-badge-red-bg);
  color: var(--anno-badge-red-text);
}

.uc-date {
  font-size: 12px;
  color: var(--vp-c-text-2);
}

.uc-body {
  margin: 0;
  font-size: 13px;
  color: var(--vp-c-text-1);
  line-height: 1.6;
  white-space: pre-wrap;
}

.uc-body a {
  color: var(--vp-c-brand-1);
  text-decoration: underline;
  text-underline-offset: 2px;
  word-break: break-all;
}

.uc-reply-toggle {
  margin-top: 6px;
  padding: 0;
  font-size: 13px;
  color: var(--vp-c-brand-1);
  background: none;
  border: none;
  cursor: pointer;
}

.uc-reply-toggle:hover {
  text-decoration: underline;
}

.uc-reply-form {
  margin: 8px 0 0 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.uc-reply-buttons {
  display: flex;
  align-items: center;
  gap: 12px;
}

.uc-reply-cancel {
  font-size: 13px;
  color: var(--vp-c-text-2);
  background: none;
  border: none;
  cursor: pointer;
}

.uc-replies {
  margin: 8px 0 0 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.uc-reply {
  position: relative;
  padding: 8px 12px;
  background: var(--vp-c-bg-soft);
  border-radius: 4px;
}

.uc-reply::before {
  content: '';
  position: absolute;
  left: -22px;
  top: 0;
  width: 18px;
  height: 22px;
  background-color: var(--vp-c-text-2);
  -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 18 22'%3E%3Cpath d='M2 0V18H12' fill='none' stroke='black' stroke-width='1.6'/%3E%3Cpath d='M11 14.5L17 18L11 21.5Z'/%3E%3C/svg%3E") no-repeat center / contain;
  mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 18 22'%3E%3Cpath d='M2 0V18H12' fill='none' stroke='black' stroke-width='1.6'/%3E%3Cpath d='M11 14.5L17 18L11 21.5Z'/%3E%3C/svg%3E") no-repeat center / contain;
}

.uc-reply-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.uc-reply-author {
  font-size: 12px;
  font-weight: 600;
  color: var(--vp-c-brand-1);
}

/* フォーム */
.uc-form {
  margin-top: 32px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.uc-form-title {
  font-size: 15px;
  font-weight: 700;
  margin: 0 0 4px;
}

.uc-label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
  color: var(--vp-c-text-1);
}

.uc-required {
  color: #c0392b;
  margin-left: 2px;
}

/* 暗い配色では、濃い赤と白い文字が読みにくい */
.dark .uc-required,
.dark .uc-error {
  color: #ff7b6b;
}
.dark .uc-submit {
  color: var(--anno-night);
}

.uc-input,
.uc-select,
.uc-textarea {
  padding: 7px 10px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 14px;
  line-height: 1.5;
  outline: none;
  transition: border-color 0.15s;
}
.uc-input:focus,
.uc-select:focus,
.uc-textarea:focus {
  border-color: var(--vp-c-brand-1);
}

.uc-textarea {
  resize: vertical;
  min-height: 80px;
}

.uc-submit {
  align-self: flex-start;
  padding: 8px 20px;
  background: var(--vp-c-brand-1);
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}
.uc-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.uc-submit:not(:disabled):hover {
  opacity: 0.85;
}
</style>
