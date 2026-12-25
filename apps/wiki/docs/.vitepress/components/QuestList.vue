<script setup lang="ts">
// クエスト一覧（wiki/quests）。データは tools/build-quests-data.py が作る quests-list.json。
// 選択肢はネタバレのため、クエストを開いたときだけ描く（開くまでは DOM に出さない）。
import { computed, nextTick, reactive, ref, watch } from 'vue'
import { withBase } from 'vitepress'
import data from '../../wiki/quests-list.json'
import FilterBar from './FilterBar.vue'
import { keepListInView } from './keepListInView'

interface Reward { t: string; k: string; rarity?: string | null; link?: boolean; d?: string }
interface Alt { cond: string; yes: string[]; no: string[] }
/** next は進む先すべて。par は同時に始まる先、alt は間の分かれ道の条件で分かれる先（どちらもあれば表示に使う） */
interface Result { rewards: Reward[]; next: string[]; par?: string[]; alt?: Alt[] }
interface Option extends Result { text: string; cost?: string; chance?: string; cond?: string; fail?: Result; /** ヘロン承認が +1 になる選択肢（執務日） */ heron?: number }
interface Step {
  id: string
  /** 全く同じ内容の目標が連続していた回数（2以上のときだけ） */
  count?: number
  kind: 'decision' | 'notice' | 'objective' | 'check' | 'then'
  speaker?: string | null
  title?: string | null
  text?: string | null
  options?: Option[]
  /** 通知（選択肢が1つの画面）の結果 */
  result?: Result
  met?: Result
  missed?: Result
  cond?: string
  yes?: Result
  no?: Result
}
interface Quest {
  guid: number
  /** 実機のクエストブックの題名 */
  name: string
  /** 受けるかどうかを選ぶ画面の見出し（題名と違うときだけ） */
  alt?: string
  dlc: string
  region: string
  giver: string | null
  series: string | null
  items: Reward[]
  steps: Step[]
  provisional?: boolean
  /** 仮訳の文（表示で赤くする） */
  prov?: string[]
  /** クエスト全体の説明 */
  note?: string
  guide?: string
  /** 続き物の何番目か（例 "2/5"）と、前後のクエストの guid */
  stage?: string
  prev?: number
  nextQuest?: number
}

const quests = data as Quest[]

/** 仮訳の文（q.prov）に当たる部分だけを赤くした HTML にする。元の文は HTML として無害にしてから包む */
const escapeHtml = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
function hl(q: Quest, text: string): string {
  const prov = q.prov
  if (!prov?.length) return escapeHtml(text)
  const hits: [number, number][] = []
  for (const p of prov) {
    for (let i = text.indexOf(p); i >= 0; i = text.indexOf(p, i + p.length)) hits.push([i, i + p.length])
  }
  hits.sort((a, b) => a[0] - b[0] || b[1] - a[1])
  let out = ''
  let pos = 0
  for (const [a, b] of hits) {
    if (a < pos) continue
    out += escapeHtml(text.slice(pos, a)) + `<span class="ql-prov">${escapeHtml(text.slice(a, b))}</span>`
    pos = b
  }
  return out + escapeHtml(text.slice(pos))
}
const DLCS = [...new Set(quests.map((q) => q.dlc))]
const REGIONS = ['ラティウム', 'アルビオン', 'アイギュプト', '地域の指定なし']
/** 依頼人の選択肢。依頼するクエストが多い順（同数なら名前順） */
const GIVERS = (() => {
  const counts = new Map<string, number>()
  for (const q of quests) if (q.giver) counts.set(q.giver, (counts.get(q.giver) ?? 0) + 1)
  return [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'ja')).map(([name]) => name)
})()

const selName = ref('')
const selDlc = ref('')
const selRegion = ref('')
const selGiver = ref('')
const onlyItems = ref(false)
const opened = reactive(new Set<number>())

const filtered = computed(() => {
  const name = selName.value.trim()
  return quests.filter((q) => {
    if (name && !q.name.includes(name) && !(q.alt ?? '').includes(name) && !(q.giver ?? '').includes(name)
      && !q.items.some((r) => r.t.includes(name))) return false
    if (selDlc.value && q.dlc !== selDlc.value) return false
    if (selRegion.value && (q.region || '地域の指定なし') !== selRegion.value) return false
    if (selGiver.value && q.giver !== selGiver.value) return false
    if (onlyItems.value && q.items.length === 0) return false
    return true
  })
})

/** 名前の検索欄以外で、条件を指定している欄の数（スマホの［絞り込み］に出す） */
const activeFilterCount = computed(() => [selDlc.value, selRegion.value, selGiver.value, onlyItems.value].filter(Boolean).length)
// 一覧を下までスクロールして絞り込んでも、結果が画面の外に出ないようにする
watch([selName, selDlc, selRegion, selGiver, onlyItems], () => nextTick(() => keepListInView('.ql-filters', '.ql-quest')))

function resetFilters() {
  selName.value = ''
  selDlc.value = ''
  selRegion.value = ''
  selGiver.value = ''
  onlyItems.value = false
}

/** アイテム一覧を、そのアイテム名で絞った状態で開く */
function itemHref(name: string) {
  return withBase(`/wiki/items.html?name=${encodeURIComponent(name)}`)
}

const byGuid = new Map(quests.map((q) => [q.guid, q]))

/** 続き物の前後のクエストへ移る。絞り込みで隠れていても出るように、絞り込みを外してから開く */
async function goQuest(guid: number) {
  resetFilters()
  opened.add(guid)
  await nextTick()
  const el = document.getElementById(`quest-${guid}`) as HTMLDetailsElement | null
  if (!el) return
  el.open = true
  // JSで指定した 'smooth' は CSS では止まらないので、「動きを減らす」設定はここでも見る
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
}

function onToggle(guid: number, e: Event) {
  if ((e.target as HTMLDetailsElement).open) opened.add(guid)
}

/** 選択肢の「次へ」が1つだけで、その先の目標がほかから参照されていないとき、目標を選択肢の下に入れ込む。
 *  byOption: `${選択の節id}:${選択肢の番号}` -> 入れ込む目標の節 / ids: 入れ込んだ目標の節id（単独の節としては出さない） */
interface Inlined { byOption: Map<string, Step>; ids: Set<string> }
const inlinedCache = new Map<number, Inlined>()
function inlined(q: Quest): Inlined {
  const hit = inlinedCache.get(q.guid)
  if (hit) return hit
  const steps = new Map(q.steps.map((s) => [s.id, s]))
  const refs = new Map<string, number>()
  const count = (r?: Result) => r?.next.forEach((n) => refs.set(n, (refs.get(n) ?? 0) + 1))
  for (const s of q.steps) {
    s.options?.forEach((o) => { count(o); count(o.fail) })
    count(s.met); count(s.missed); count(s.yes); count(s.no); count(s.result)
  }
  const byOption = new Map<string, Step>()
  const ids = new Set<string>()
  for (const s of q.steps) {
    s.options?.forEach((o, i) => {
      if (o.next.length !== 1 || o.fail) return
      const t = steps.get(o.next[0])
      if (t && t.kind === 'objective' && refs.get(t.id) === 1 && !ids.has(t.id)) {
        byOption.set(`${s.id}:${i}`, t)
        ids.add(t.id)
      }
    })
  }
  const out = { byOption, ids }
  inlinedCache.set(q.guid, out)
  return out
}

/** 単独の節として出す節（選択肢の下に入れ込んだ目標を除く） */
function visibleSteps(q: Quest): Step[] {
  const ids = inlined(q).ids
  return q.steps.filter((s) => !ids.has(s.id))
}

/** 進む先の表示。同時に始まる先と、条件で分かれる先があれば、それが分かる言い方にする */
function nextLines(r: Result): string[] {
  if (!r.par && !r.alt) return r.next.map((n) => `${n}へ`)
  const side = (names: string[]) => (names.length ? `${names.join('・')}へ` : 'そこで終わり')
  const lines: string[] = []
  if (r.par?.length) lines.push(`同時に始まる: ${r.par.join('・')}`)
  for (const a of r.alt ?? []) lines.push(`条件（${a.cond}）なら ${side(a.yes)}、そうでなければ ${side(a.no)}`)
  return lines
}

/** 満たす場合と満たさない場合の結果（報酬と進む先）が同じか */
function sameResult(a?: Result, b?: Result) {
  const key = (r?: Result) => JSON.stringify([r?.rewards ?? [], r?.next ?? [], r?.par ?? [], r?.alt ?? []])
  return key(a) === key(b)
}

/** 目標は達成・未達成、分かれ道は満たす・満たさない。中身の無い側は出さない。分かれ道で両方が同じなら、1つにまとめる */
function branches(s: Step): [string, Result][] {
  if (s.kind === 'check' && s.yes && s.no && sameResult(s.yes, s.no)) {
    return isEmpty(s.yes) ? [] : [['どちらでも', s.yes]]
  }
  const pairs: [string, Result | undefined][] = s.kind === 'objective'
    ? [['達成', s.met], ['未達成', s.missed]]
    : s.kind === 'then'
      ? [['', s.yes]]
      : [['満たす', s.yes], ['満たさない', s.no]]
  return pairs.filter((p): p is [string, Result] => !isEmpty(p[1]))
}

function isEmpty(r?: Result) {
  return !r || (r.rewards.length === 0 && r.next.length === 0)
}
</script>

<template>
  <div class="ql">
    <FilterBar class="ql-filters" :active-count="activeFilterCount">
      <template #main>
        <label><strong>名前:</strong>
          <input v-model="selName" type="text" placeholder="名前や報酬" />
        </label>
      </template>
      <template #count>{{ filtered.length }} 件</template>
      <label><strong>DLC:</strong>
        <select v-model="selDlc">
          <option value="">すべて</option>
          <option v-for="d in DLCS" :key="d" :value="d">{{ d }}</option>
        </select>
      </label>
      <label><strong>地域:</strong>
        <select v-model="selRegion">
          <option value="">すべて</option>
          <option v-for="r in REGIONS" :key="r" :value="r">{{ r }}</option>
        </select>
      </label>
      <label><strong>依頼人:</strong>
        <select v-model="selGiver">
          <option value="">すべて</option>
          <option v-for="g in GIVERS" :key="g" :value="g">{{ g }}</option>
        </select>
      </label>
      <label class="ql-check"><input v-model="onlyItems" type="checkbox" /> アイテムがもらえるものだけ</label>
      <button type="button" class="ql-reset" @click="resetFilters">リセット</button>
    </FilterBar>

    <details v-for="q in filtered" :id="`quest-${q.guid}`" :key="q.guid" class="ql-quest" @toggle="onToggle(q.guid, $event)">
      <summary>
        <span class="ql-name" v-html="hl(q, q.name)"></span>
        <span v-if="q.alt" class="ql-alt">受ける画面の見出し: {{ q.alt }}</span>
        <span class="ql-tags">
          <span class="ql-tag">{{ q.dlc }}</span>
          <span v-if="q.region" class="ql-tag">{{ q.region }}</span>
          <span v-if="q.cat" class="ql-tag">{{ q.cat }}</span>
          <span v-if="q.giver" class="ql-tag">依頼人: {{ q.giver }}</span>
          <span v-if="q.series" class="ql-tag">続き物: {{ q.series }}<template v-if="q.stage">（{{ q.stage }}）</template></span>
          <span v-if="q.provisional" class="ql-tag ql-tag-warn">仮訳あり</span>
          <a v-if="q.guide" :href="withBase(q.guide)" class="ql-tag ql-tag-guide" @click.stop>詳しい説明（流れ図）</a>
        </span>
        <span v-if="q.items.length" class="ql-items">
          <template v-for="r in q.items" :key="r.t">
            <a v-if="r.link" :href="itemHref(r.t)" class="ql-item ql-item-link" @click.stop>{{ r.t }}</a>
            <span v-else class="ql-item">{{ r.t }}</span>
          </template>
        </span>
      </summary>

      <div v-if="opened.has(q.guid)" class="ql-body">
        <p v-if="!q.steps.length" class="ql-note">選択肢の無いクエストです。上の札のアイテムが報酬として手に入ります（入手先の情報から）。</p>
        <div v-if="q.prev || q.nextQuest" class="ql-chain">
          <button v-if="q.prev" type="button" class="ql-chain-btn" @click="goQuest(q.prev)">前: {{ byGuid.get(q.prev)?.name }}</button>
          <button v-if="q.nextQuest" type="button" class="ql-chain-btn" @click="goQuest(q.nextQuest)">次: {{ byGuid.get(q.nextQuest)?.name }}</button>
        </div>
        <p v-if="q.note" class="ql-note">{{ q.note }}</p>
        <p v-if="q.provisional" class="ql-note">このクエストは、ゲームのデータに日本語の文が無い所があり、その部分はこのサイトで仮に訳しています。</p>
        <div v-for="s in visibleSteps(q)" :key="s.id" class="ql-step">
          <template v-if="s.kind === 'decision'">
            <div class="ql-step-head">
              <span class="ql-id">{{ s.id }}</span>
              <span v-if="s.title" class="ql-title" v-html="hl(q, s.title)"></span>
              <span v-if="s.speaker" class="ql-speaker">（{{ s.speaker }}）</span>
            </div>
            <p v-if="s.text" class="ql-text" v-html="hl(q, s.text)"></p>
            <ul class="ql-opts">
              <li v-for="(o, i) in s.options" :key="i">
                <div class="ql-opt-text" :class="{ 'ql-heron-text': o.heron }" v-html="hl(q, `「${o.text}」`)"></div>
                <div v-if="o.cost || o.chance || o.cond || o.heron" class="ql-meta">
                  <span v-if="o.heron" class="ql-heron">ヘロン承認 +{{ o.heron }}</span>
                  <span v-if="o.cost">費用: {{ o.cost }}</span>
                  <span v-if="o.chance">成功率 {{ o.chance }}</span>
                  <span v-if="o.cond">条件: {{ o.cond }}</span>
                </div>
                <div class="ql-result">
                  <span v-if="o.chance" class="ql-label">成功</span>
                  <template v-for="r in o.rewards" :key="r.t"><span class="ql-reward" :class="'ql-k-' + r.k" v-html="hl(q, r.t)"></span><span v-if="r.d" class="ql-reward-detail">{{ r.d }}</span></template>
                  <template v-if="!inlined(q).byOption.has(s.id + ':' + i)">
                    <span v-for="t in nextLines(o)" :key="t" class="ql-next">{{ t }}</span>
                  </template>
                  <span v-if="isEmpty(o)" class="ql-none">報酬なし</span>
                </div>
                <div v-if="inlined(q).byOption.get(s.id + ':' + i)" class="ql-inline">
                  <div class="ql-step-head">
                    <span class="ql-id">{{ inlined(q).byOption.get(s.id + ':' + i)!.id }}</span>
                    <span class="ql-title" v-html="hl(q, inlined(q).byOption.get(s.id + ':' + i)!.text ?? '')"></span>
                  </div>
                  <div v-for="[label, r] in branches(inlined(q).byOption.get(s.id + ':' + i)!)" :key="label" class="ql-result">
                    <span v-if="label" class="ql-label">{{ label }}</span>
                    <template v-for="x in r.rewards" :key="x.t"><span class="ql-reward" :class="'ql-k-' + x.k" v-html="hl(q, x.t)"></span><span v-if="x.d" class="ql-reward-detail">{{ x.d }}</span></template>
                    <span v-for="t in nextLines(r)" :key="t" class="ql-next">{{ t }}</span>
                  </div>
                </div>
                <div v-if="o.fail" class="ql-result">
                  <span class="ql-label">失敗</span>
                  <template v-for="r in o.fail.rewards" :key="r.t"><span class="ql-reward" :class="'ql-k-' + r.k" v-html="hl(q, r.t)"></span><span v-if="r.d" class="ql-reward-detail">{{ r.d }}</span></template>
                  <span v-for="t in nextLines(o.fail)" :key="t" class="ql-next">{{ t }}</span>
                  <span v-if="isEmpty(o.fail)" class="ql-none">報酬なし</span>
                </div>
              </li>
            </ul>
          </template>

          <template v-else-if="s.kind === 'notice'">
            <div class="ql-step-head">
              <span class="ql-id">{{ s.id }}</span>
              <span v-if="s.title" class="ql-title" v-html="hl(q, s.title)"></span>
              <span v-if="s.speaker" class="ql-speaker">（{{ s.speaker }}）</span>
            </div>
            <p v-if="s.text" class="ql-text" v-html="hl(q, s.text)"></p>
            <div v-if="s.result && !isEmpty(s.result)" class="ql-result">
              <template v-for="r in s.result.rewards" :key="r.t"><span class="ql-reward" :class="'ql-k-' + r.k" v-html="hl(q, r.t)"></span><span v-if="r.d" class="ql-reward-detail">{{ r.d }}</span></template>
              <span v-for="t in nextLines(s.result)" :key="t" class="ql-next">{{ t }}</span>
            </div>
          </template>

          <template v-else-if="s.kind === 'objective'">
            <div class="ql-step-head"><span class="ql-id">{{ s.id }}</span> <span class="ql-title" v-html="hl(q, s.text ?? '')"></span><span v-if="s.count" class="ql-count">×{{ s.count }}</span></div>
            <div v-for="[label, r] in branches(s)" :key="label" class="ql-result">
              <template v-if="r">
                <span v-if="label" class="ql-label">{{ label }}</span>
                <template v-for="x in r.rewards" :key="x.t"><span class="ql-reward" :class="'ql-k-' + x.k" v-html="hl(q, x.t)"></span><span v-if="x.d" class="ql-reward-detail">{{ x.d }}</span></template>
                <span v-for="t in nextLines(r)" :key="t" class="ql-next">{{ t }}</span>
              </template>
            </div>
          </template>

          <template v-else>
            <div class="ql-step-head">
              <span class="ql-id">{{ s.id }}</span>
              <span v-if="s.kind === 'check'" class="ql-cond">条件: {{ s.cond }}</span>
            </div>
            <div v-for="[label, r] in branches(s)" :key="label" class="ql-result">
              <template v-if="r">
                <span v-if="label" class="ql-label">{{ label }}</span>
                <template v-for="x in r.rewards" :key="x.t"><span class="ql-reward" :class="'ql-k-' + x.k" v-html="hl(q, x.t)"></span><span v-if="x.d" class="ql-reward-detail">{{ x.d }}</span></template>
                <span v-for="t in nextLines(r)" :key="t" class="ql-next">{{ t }}</span>
              </template>
            </div>
          </template>
        </div>
      </div>
    </details>
  </div>
</template>

<style scoped>
.ql-filters label { display: flex; align-items: center; gap: 6px; font-size: 14px; }
.ql-filters label strong { white-space: nowrap; }
.ql-filters input[type='text'], .ql-filters select {
  border: 1px solid var(--vp-c-divider);
  border-radius: 4px;
  padding: 2px 6px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  max-width: 100%;
}
.ql-filters input[type='text'] { width: 15em; }
.ql-reset {
  border: 1px solid var(--vp-c-divider);
  border-radius: 4px;
  padding: 2px 10px;
  background: var(--vp-c-bg);
}

.ql-quest {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  margin: 8px 0;
  background: var(--vp-c-bg);
}
.ql-quest > summary {
  cursor: pointer;
  padding: 10px 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;
  align-items: baseline;
}
.ql-quest[open] > summary { border-bottom: 1px solid var(--vp-c-divider); }
.ql-name { font-weight: 700; }
.ql-tags { display: flex; flex-wrap: wrap; gap: 4px; }
.ql-tag {
  font-size: 12px;
  color: var(--vp-c-text-2);
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  padding: 0 8px;
}
.ql-items { display: flex; flex-wrap: wrap; gap: 4px; width: 100%; }
.ql-item-link { color: inherit; text-decoration: underline; text-underline-offset: 2px; }
.ql-item-link:hover { color: var(--vp-c-brand-1); }
.ql-item, .ql-k-item {
  font-size: 12px;
  border: 1px solid var(--vp-c-green-2);
  background: var(--vp-c-green-soft);
  border-radius: 4px;
  padding: 0 6px;
}

.ql-body { padding: 8px 12px 12px; }
.ql-step { border-left: 3px solid var(--vp-c-divider); padding: 4px 0 4px 10px; margin: 8px 0; }
.ql-step-head { font-size: 14px; }
.ql-id { font-weight: 700; color: var(--vp-c-brand-1); margin-right: 4px; }
.ql-title { font-weight: 600; }
.ql-speaker, .ql-cond { color: var(--vp-c-text-2); font-size: 13px; }
.ql-text { font-size: 13px; color: var(--vp-c-text-2); margin: 4px 0 !important; line-height: 1.6; }
.ql-opts { list-style: none; margin: 4px 0 0 !important; padding: 0 !important; }
.ql-opts > li { margin: 6px 0 !important; padding: 6px 8px; border-radius: 6px; background: var(--vp-c-bg-soft); }
.ql-opt-text { font-size: 14px; font-weight: 600; }
.ql-inline { margin: 6px 0 0 8px; padding: 2px 0 2px 10px; border-left: 2px solid var(--vp-c-divider); }
.ql-meta { display: flex; flex-wrap: wrap; gap: 2px 10px; font-size: 12px; color: var(--vp-c-text-2); }
.ql-result { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; margin-top: 4px; font-size: 13px; }
.ql-label { font-size: 12px; color: var(--vp-c-text-2); }
.ql-reward {
  font-size: 12px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 4px;
  padding: 0 6px;
  background: var(--vp-c-bg);
}
/* 効果の札の隣に出す、効果の中身（例: パトリキの住居: 幸福度 +2（4時間）） */
.ql-count { margin-left: 6px; font-size: 12px; font-weight: 600; color: var(--vp-c-brand-1); }
.ql-reward-detail { font-size: 12px; color: var(--vp-c-text-2); margin-right: 8px; }
.ql-next { font-size: 12px; color: var(--vp-c-brand-1); }
.ql-tag-guide { color: var(--vp-c-brand-1); border-color: var(--vp-c-brand-1); text-decoration: none; }
.ql-tag-guide:hover { background: var(--vp-c-brand-soft); }
.ql-tag-warn { color: var(--vp-c-warning-1); border-color: var(--vp-c-warning-2); }
.ql-heron { font-weight: 700; color: var(--vp-c-danger-1); }
.ql-heron-text { color: var(--vp-c-danger-1); }
:deep(.ql-prov) { color: var(--vp-c-danger-1); }
.ql-note { font-size: 13px; color: var(--vp-c-text-2); margin: 4px 0 8px !important; }
.ql-none { font-size: 12px; color: var(--vp-c-text-3); }
.ql-alt { display: block; font-size: 12px; color: var(--vp-c-text-2); }
.ql-chain { display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0 8px; }
.ql-chain-btn {
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 4px;
  padding: 2px 10px;
  font-size: 13px;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-bg);
  text-align: left;
  overflow-wrap: anywhere;
}
.ql-chain-btn:hover { background: var(--vp-c-brand-soft); }

@media (max-width: 959px) {
  .ql-filters input[type='text'] { width: 100%; }
  /* 依頼人の選択肢は名前が長いものがあり、欄が選択肢の幅に広がって右にはみ出すので、欄の幅に収める */
  .ql-filters label { max-width: 100%; }
  .ql-filters select { min-width: 0; max-width: 100%; }
}
</style>
