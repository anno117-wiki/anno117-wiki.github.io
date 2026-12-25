<template>
  <div class="zoom-bar">
    <button class="zoom-btn" @click="zoomStep(-0.05)" :disabled="zoom <= 0.3">−</button>
    <span class="zoom-label">{{ Math.round(zoom * 100) }}%</span>
    <button class="zoom-btn" @click="zoomStep(0.05)" :disabled="zoom >= 1.0">＋</button>
    <input type="range" min="0.3" max="1" step="0.05" v-model.number="zoom" class="zoom-slider" aria-label="表示の拡大率">
  </div>

  <div v-if="selected" class="detail-panel">
    <div class="detail-header">
      <span :class="['color-dot', `dot-${selected.color.toLowerCase()}`]"></span>
      <strong>{{ selected.label }}</strong>
      <span v-if="selected.isGate" class="gate-badge">ゲート</span>
      <span v-if="selected.isRepeatable" class="gate-badge repeat-badge">繰り返し研究できます</span>
      <button class="close-btn" @click="selected = null">×</button>
    </div>
    <div class="detail-body">
      <div v-if="selected.knowledgeCost" class="detail-row">
        <span class="detail-key">知識コスト</span>
        <span class="detail-val">{{ formatKnowledge(selected.knowledgeCost) }}</span>
      </div>
      <div v-if="selected.effectJa" class="detail-row full">
        <span class="detail-key">効果</span>
        <span class="detail-val">{{ stripTags(selected.effectJa) }}</span>
      </div>
      <div v-if="selected.descJa" class="detail-row full">
        <span class="detail-key">研究条件</span>
        <span class="detail-val">{{ stripTags(selected.descJa) }}</span>
      </div>
    </div>
  </div>

  <div
    class="tree-viewport"
    :style="`zoom: ${zoom};`"
    :class="{ 'is-panning': panState?.didMove }"
    ref="viewportEl"
    @mousedown="onViewportMousedown"
  >
    <ClientOnly>
      <TechLinks :branch="branch" :meta="meta" :techs="techs" :color="BRANCH_COLORS[branch] ?? BRANCH_COLOR_FALLBACK" />
    </ClientOnly>
    <div class="tech-grid" :style="gridVars()">
      <div
        v-for="tech in techs"
        :key="tech.guid"
        :class="['tech-cell', `color-${tech.color.toLowerCase()}`, { 'is-gate': tech.isGate, 'is-repeatable': tech.isRepeatable, 'is-selected': selected?.guid === tech.guid }]"
        :style="gridStyle(tech)"
        @mouseenter="onEnter(tech, $event)"
        @mousemove="onMove($event)"
        @mouseleave="onLeave"
        tabindex="0"
        role="button"
        :aria-pressed="selected?.guid === tech.guid"
        @click="selectTech(tech)"
        @keydown.enter.prevent="selectTech(tech)"
        @keydown.space.prevent="selectTech(tech)"
      >
        <svg v-if="tech.isRepeatable" class="rep-wreath" :width="WR.W" :height="WR.H" :viewBox="`0 0 ${WR.W} ${WR.H}`" aria-hidden="true" focusable="false">
          <path v-for="(d, i) in WR.stems" :key="'s' + i" :d="d" class="rep-stem" />
          <path v-for="(l, i) in WR.leaves" :key="'l' + i" :d="l.d" :transform="l.tf" class="rep-leaf" />
          <circle :cx="WR.cx" :cy="WR.bowY" r="3" class="rep-leaf" />
        </svg>
        <span v-if="tech.iconName || (tech.isGate && tech.knowledgeCost)" class="tech-head">
          <img v-if="tech.iconName" :class="['tech-icon', { 'is-white': tech.iconWhite }]" :src="withBase(`/icons/tech/${tech.iconName}.webp`)" alt="" width="34" height="34" loading="lazy" />
          <span v-if="tech.isGate && tech.knowledgeCost" class="gate-cost">{{ formatKnowledge(tech.knowledgeCost) }}</span>
        </span>
        <span class="tech-label">{{ tech.label }}</span>
      </div>
    </div>
  </div>

  <SkillEffectList :techs="techs" />

  <Teleport to="body">
    <div v-if="hoveredTech && !selected" class="tech-tooltip" :style="tooltipStyle">
      <div class="tt-name">{{ hoveredTech.label }}</div>
      <div v-if="hoveredTech.effectJa" class="tt-effect">{{ stripTags(hoveredTech.effectJa) }}</div>
      <div v-if="hoveredTech.knowledgeCost" class="tt-cost">知識コスト: {{ formatKnowledge(hoveredTech.knowledgeCost) }}</div>
      <div v-if="hoveredTech.isGate" class="tt-gate">ゲート（フェーズ解放条件）</div>
      <div v-if="hoveredTech.isRepeatable" class="tt-gate">繰り返し研究できます</div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import SkillEffectList from './SkillEffectList.vue'
import { withBase } from 'vitepress'
import { stripTags, formatKnowledge } from './techFormat'
import { CELL_W, CELL_R, BOX_W, BOX_H } from './techGrid'
import { BRANCH_COLORS, BRANCH_COLOR_FALLBACK } from './branchColors'

interface TechEntry {
  guid: string
  label: string
  color: string
  isGate: boolean
  isRepeatable?: boolean
  knowledgeCost: number | null
  effectJa: string
  descJa: string
  gridX: number
  annoR?: number
}
interface BranchMeta {
  minX: number
  maxX: number
  minY: number
  maxY: number
  minR?: number
  maxR?: number
}

const props = defineProps<{
  branch: string
  techs: TechEntry[]
  meta: BranchMeta
}>()

const hoveredTech = ref<any>(null)
const tooltipStyle = ref('')
const selected = ref<any>(null)
const zoom = ref(0.6)

// 繰り返し研究できるスキルの飾り枠(月桂冠風)。マス(96x62)の周りに、葉の付いた枝を左右に1本ずつ描く
const WR = (() => {
  const rx = 60, ry = 30 + (BOX_H - 40) / 2, pad = 14
  const W = 2 * (rx + pad), H = 2 * (ry + pad), cx = W / 2, cy = H / 2
  const n = 6, phiMax = Math.PI * 0.78, len = 8, wd = 2.6
  const stems: string[] = []
  const leaves: { d: string; tf: string }[] = []
  for (const side of [-1, 1]) {
    let d = ''
    for (let k = 0; k <= 24; k++) {
      const phi = (k / 24) * phiMax
      d += (k ? 'L' : 'M') + (cx + side * rx * Math.sin(phi)).toFixed(1) + ',' + (cy + ry * Math.cos(phi)).toFixed(1)
    }
    stems.push(d)
    for (let k = 0; k < n; k++) {
      const phi = (k / (n - 1)) * phiMax * 0.98
      const x = cx + side * rx * Math.sin(phi)
      const y = cy + ry * Math.cos(phi)
      const base = (Math.atan2(-ry * Math.sin(phi), side * rx * Math.cos(phi)) * 180) / Math.PI
      for (const off of [-38, 38]) {
        leaves.push({
          d: `M0,0 Q${len / 2},${-wd} ${len},0 Q${len / 2},${wd} 0,0Z`,
          tf: `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(base + off).toFixed(1)})`,
        })
      }
    }
  }
  return { W, H, cx, bowY: cy + ry + 1, stems, leaves }
})()

function gridStyle(tech: TechEntry) {
  const m = props.meta
  if (!m) return ''
  const x = (tech.gridX - m.minX) * CELL_W
  const y = (tech.annoR! - m.minR!) * CELL_R
  return `position:absolute;left:${x}px;top:${y}px;width:${BOX_W}px;height:${BOX_H}px;`
}

function gridVars() {
  const m = props.meta
  if (!m) return ''
  const w = (m.maxX - m.minX) * CELL_W + BOX_W
  const h = (m.maxR! - m.minR!) * CELL_R + BOX_H
  return `width:${w}px;height:${h}px;`
}

function onEnter(tech: any, e: MouseEvent) {
  hoveredTech.value = tech
  positionTooltip(e)
}
function onMove(e: MouseEvent) {
  if (hoveredTech.value) positionTooltip(e)
}
function positionTooltip(e: MouseEvent) {
  tooltipStyle.value = `left:${e.clientX + 14}px;top:${e.clientY + 14}px;`
}
function onLeave() { hoveredTech.value = null }

function selectTech(tech: any) {
  if (panState.value?.didMove) return
  selected.value = selected.value?.guid === tech.guid ? null : tech
}

function zoomStep(d: number) {
  zoom.value = Math.min(1.0, Math.max(0.3, +(zoom.value + d).toFixed(2)))
}

// パン操作
interface PanState {
  startX: number
  startY: number
  scrollLeft: number
  scrollTop: number
  didMove: boolean
}
const panState = ref<PanState | null>(null)
const viewportEl = ref<HTMLElement>()

function onViewportMousedown(e: MouseEvent) {
  if (e.button !== 0) return
  const el = viewportEl.value
  if (!el) return
  panState.value = {
    startX: e.clientX,
    startY: e.clientY,
    scrollLeft: el.scrollLeft,
    scrollTop: el.scrollTop,
    didMove: false,
  }
}

function onWindowMousemove(e: MouseEvent) {
  if (!panState.value || !viewportEl.value) return
  const dx = e.clientX - panState.value.startX
  const dy = e.clientY - panState.value.startY
  if (Math.abs(dx) > 3 || Math.abs(dy) > 3) panState.value.didMove = true
  viewportEl.value.scrollLeft = panState.value.scrollLeft - dx
  viewportEl.value.scrollTop = panState.value.scrollTop - dy
}

function onWindowMouseup() {
  panState.value = null
}

onMounted(() => {
  window.addEventListener('mousemove', onWindowMousemove)
  window.addEventListener('mouseup', onWindowMouseup)
})
onUnmounted(() => {
  window.removeEventListener('mousemove', onWindowMousemove)
  window.removeEventListener('mouseup', onWindowMouseup)
})
</script>

<style scoped>
.zoom-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  font-size: 0.85rem;
}
.zoom-btn {
  width: 28px; height: 28px;
  border: 1px solid var(--vp-c-divider); border-radius: 4px;
  cursor: pointer; background: var(--vp-c-bg); color: var(--vp-c-text-1);
  font-size: 1rem; line-height: 1;
  display: flex; align-items: center; justify-content: center;
}
.zoom-btn:disabled { opacity: 0.4; cursor: default; }
.zoom-label { min-width: 40px; text-align: center; }
.zoom-slider { flex: 1; max-width: 160px; accent-color: var(--vp-c-brand); }

.detail-panel {
  margin-bottom: 16px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px; overflow: hidden;
  position: sticky; top: 60px; z-index: 10;
  background: var(--vp-c-bg);
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.detail-header {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 12px;
  background: var(--vp-c-bg-soft);
  border-bottom: 1px solid var(--vp-c-divider);
  font-size: 0.9rem;
}
.color-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dot-green   { background: #22c55e; }
.dot-purple  { background: #a855f7; }
.dot-rustred { background: #ef4444; }
.dot-blue    { background: #3b82f6; }
.dot-brown   { background: #b45309; }
.dot-yellow  { background: #ca8a04; }
.gate-badge {
  background: #f59e0b; color: #fff;
  border-radius: 4px; padding: 1px 7px;
  font-size: 0.72rem; font-weight: 600;
}
.close-btn {
  margin-left: auto; border: none; background: none;
  cursor: pointer; color: var(--vp-c-text-2); font-size: 1.1rem; padding: 0 4px;
}
.detail-body { padding: 8px 12px; display: flex; flex-wrap: wrap; gap: 4px 24px; }
.detail-row { display: flex; align-items: baseline; gap: 6px; font-size: 0.82rem; }
.detail-row.full { width: 100%; }
.detail-key { color: var(--vp-c-text-2); white-space: nowrap; flex-shrink: 0; }
.detail-val { color: var(--vp-c-text-1); }
.detail-val.mono { font-family: monospace; font-size: 0.76rem; }

.tree-viewport {
  overflow: auto;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: var(--vp-c-bg-soft);
  padding: 18px; /* 繰り返しスキルの飾り枠が、端でも切れない余白。TechLinks.vue の線の位置(top/left)と同じ値にする */
  position: relative;
  cursor: grab;
  user-select: none;
}
.tree-viewport.is-panning {
  cursor: grabbing;
}

.tech-grid {
  position: relative;
}

.tech-cell {
  border: 1px solid transparent;
  border-radius: 6px;
  padding: 1px 2px 0; /* 文字11pxで2行が収まる余白 */
  font-size: 11px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.1s, box-shadow 0.1s;
  line-height: 1.15;
  position: relative;
}
.tech-cell:hover { transform: scale(1.06); box-shadow: 0 2px 8px rgba(0,0,0,0.2); z-index: 2; position: relative; }
.is-selected { outline: 2px solid #fff; outline-offset: 1px; box-shadow: 0 0 0 3px rgba(0,0,0,0.3); z-index: 3; position: relative; }
.tech-head { display: flex; align-items: center; justify-content: center; gap: 4px; }
.tech-icon { width: 34px; height: 34px; flex: none; }
/* ゲートは枠が太く、文字が2行になることもあるので、アイコンを小さくしてコストと横に並べる */
/* キーボードで選んでいる枠 */
.tech-cell:focus-visible { outline: 4px solid #1d4ed8; outline-offset: 3px; z-index: 2; }
.dark .tech-cell:focus-visible { outline-color: #93c5fd; }
.tech-cell.is-gate .tech-icon { width: 26px; height: 26px; }
/* ほぼ白いアイコンは、淡い背景で消えるので暗い丸の下地を敷く */
.tech-icon.is-white { background: rgba(30, 30, 50, 0.6); border-radius: 50%; padding: 3px; box-sizing: border-box; }
.gate-cost { font-size: 11px; font-weight: 700; margin-bottom: 0; }
.tech-label { line-height: 1.15; }

.color-green   { background: #dcfce7; border-color: #86efac; color: #14532d; }
.color-green   .gate-cost { color: #16a34a; }
.color-purple  { background: #f3e8ff; border-color: #d8b4fe; color: #4c1d95; }
.color-purple  .gate-cost { color: #7c3aed; }
.color-rustred { background: #fee2e2; border-color: #fca5a5; color: #7f1d1d; }
.color-rustred .gate-cost { color: #dc2626; }
.color-blue    { background: #dbeafe; border-color: #93c5fd; color: #1e3a8a; }
.color-blue    .gate-cost { color: #2563eb; }
.color-brown   { background: #fef3c7; border-color: #fcd34d; color: #78350f; }
.color-brown   .gate-cost { color: #b45309; }
.color-yellow  { background: #fefce8; border-color: #fde047; color: #713f12; }
.color-yellow  .gate-cost { color: #ca8a04; }

.dark .color-green   { background: #14532d; border-color: #16a34a; color: #bbf7d0; }
.dark .color-purple  { background: #4c1d95; border-color: #7c3aed; color: #e9d5ff; }
.dark .color-rustred { background: #7f1d1d; border-color: #dc2626; color: #fecaca; }
.dark .color-blue    { background: #1e3a8a; border-color: #2563eb; color: #bfdbfe; }
.dark .color-brown   { background: #78350f; border-color: #b45309; color: #fde68a; }
.dark .color-yellow  { background: #713f12; border-color: #ca8a04; color: #fef08a; }
.dark .color-green .gate-cost { color: #4ade80; }
.dark .color-purple .gate-cost { color: #c084fc; }
.dark .color-rustred .gate-cost { color: #f87171; }
.dark .color-blue .gate-cost { color: #60a5fa; }
.dark .color-brown .gate-cost { color: #fcd34d; }
.dark .color-yellow .gate-cost { color: #fde047; }

/* ゲートは、どの色のツリーでも目立つように、琥珀色の背景と太い枠にする（色の定義より後ろに置いて、色ごとの背景を上書きする） */
.tech-cell.is-gate { border-width: 3px; border-color: #b45309; background: #fde68a; color: #451a03; font-weight: 600; box-shadow: 0 0 0 2px #fbbf24, 0 0 8px rgba(180,83,9,0.55); }
.tech-cell.is-gate .gate-cost { color: #92400e; }
.dark .tech-cell.is-gate { border-color: #fbbf24; background: #b45309; color: #fffbeb; box-shadow: 0 0 0 2px #b45309, 0 0 10px rgba(251,191,36,0.55); }
.dark .tech-cell.is-gate .gate-cost { color: #fef3c7; }

/* 繰り返し研究できるスキル: 月桂冠風の飾り枠 */
.tech-cell.is-repeatable { overflow: visible; z-index: 1; }
.rep-wreath { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); pointer-events: none; z-index: -1; overflow: visible; }
.rep-leaf { fill: #d4a017; stroke: #7a5a00; stroke-width: 0.5; }
.rep-stem { fill: none; stroke: #7a5a00; stroke-width: 1; }
.dark .rep-leaf { fill: #fbbf24; stroke: #92400e; }
.dark .rep-stem { stroke: #92400e; }
.repeat-badge { background: #d4a017; color: #451a03; }
</style>

<style>
.tech-tooltip {
  position: fixed; z-index: 9999;
  max-width: 280px;
  background: var(--vp-c-bg-elv, #fff);
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px; padding: 8px 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  pointer-events: none;
}
.tech-tooltip .tt-name   { font-weight: bold; font-size: 0.85rem; margin-bottom: 3px; }
.tech-tooltip .tt-effect { font-size: 0.78rem; color: var(--vp-c-text-1); line-height: 1.4; margin-bottom: 3px; }
.tech-tooltip .tt-cost   { font-size: 0.78rem; color: #f59e0b; }
.tech-tooltip .tt-gate   { font-size: 0.75rem; color: #6b7280; margin-top: 2px; }
</style>
