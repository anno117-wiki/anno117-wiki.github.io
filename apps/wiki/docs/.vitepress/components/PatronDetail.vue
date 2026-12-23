<template>
  <div class="patron-detail">
    <p class="patron-desc">{{ patron.descJa }}</p>

    <div class="patron-block wonder">
      <div class="block-label">崇拝の効果（世界の信仰 {{ wonderThreshold.toLocaleString() }} で解放）</div>
      <div class="block-body">{{ patron.wonder.descJa }}</div>
      <div v-if="patron.wonder.targets?.length" class="block-body">対象：{{ patron.wonder.targets.join('、') }}</div>
      <div v-for="g in patron.wonder.targetGroups" :key="g.label" class="block-body">対象（{{ g.label }}）：{{ g.names.join('、') }}</div>
    </div>

    <div class="patron-block">
      <div class="block-label">局所効果1（島単位）：{{ effect1.titleJa }}</div>
      <div class="block-body">
        <span v-if="effect1.targets.length">生産が増加。対象：{{ effect1.targets.join('、') }}</span>
        <span v-else>{{ effect1.descJa }}</span>
        <span class="muted">{{ effect1.note ?? '（信仰値ごとの増加率は上の表の「8柱共通」の列と同じ）' }}</span>
      </div>
      <template v-if="effect1.showMilestones">
        <!-- PC: 信仰値を横に並べる -->
        <table class="milestone-table milestone-wide">
          <thead>
            <tr><th>島の信仰値</th><th v-for="[devotion] in effect1.milestones" :key="devotion">{{ devotion.toLocaleString() }}</th></tr>
          </thead>
          <tbody>
            <tr><th>生産性</th><td v-for="[devotion, scale] in effect1.milestones" :key="devotion">+{{ scale }}%</td></tr>
          </tbody>
        </table>
        <!-- スマホ: 信仰値を縦に並べる（横スクロールさせない） -->
        <table class="milestone-table milestone-tall">
          <thead>
            <tr><th>島の信仰値</th><th>生産性</th></tr>
          </thead>
          <tbody>
            <tr v-for="[devotion, scale] in effect1.milestones" :key="devotion"><td>{{ devotion.toLocaleString() }}</td><td>+{{ scale }}%</td></tr>
          </tbody>
        </table>
      </template>
    </div>

    <div class="patron-block">
      <div class="block-label">局所効果2（島単位）：{{ effect2.titleJa }}</div>
      <div class="block-body">
        {{ effect2.descJa }}
        <span v-if="effect2.targets.length && !isGeneric(effect2.targets)">対象：{{ effect2.targets.join('、') }}</span>
      </div>
      <!-- PC: 信仰値を横に並べる -->
      <table class="milestone-table milestone-wide">
        <thead>
          <tr><th>島の信仰値</th><th v-for="[devotion] in effect2.milestones" :key="devotion">{{ devotion.toLocaleString() }}</th></tr>
        </thead>
        <tbody>
          <tr v-for="row in effect2Rows" :key="row.label"><th>{{ row.label }}</th><td v-for="[devotion, scale] in effect2.milestones" :key="devotion">{{ formatValue(row, scale) }}</td></tr>
        </tbody>
      </table>
      <!-- スマホ: 信仰値を縦に並べる（横スクロールさせない） -->
      <table class="milestone-table milestone-tall">
        <thead>
          <tr><th>島の信仰値</th><th v-for="row in effect2Rows" :key="row.label">{{ row.label }}</th></tr>
        </thead>
        <tbody>
          <tr v-for="[devotion, scale] in effect2.milestones" :key="devotion"><td>{{ devotion.toLocaleString() }}</td><td v-for="row in effect2Rows" :key="row.label">{{ formatValue(row, scale) }}</td></tr>
        </tbody>
      </table>
    </div>

    <div class="patron-block">
      <div class="block-label">高揚の効果（世界の信仰 {{ dominantThreshold.toLocaleString() }} 以上の最多信仰の1柱）：{{ patron.dominant.titleJa }}</div>
      <div class="block-body">{{ patron.dominant.descJa }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface LocalEffect {
  titleJa: string
  descJa: string
  targets: string[]
  note?: string
  /** 全神共通の表と段階が違う神だけ、自分の表を出す */
  showMilestones?: boolean
  milestones: [number, number][]
  display?: { rows: { label: string; multiplier: number; sign: string; unit: string }[] }
}

interface Patron {
  descJa: string
  wonder: { descJa: string; targets?: string[]; targetGroups?: { label: string; names: string[] }[] }
  local: LocalEffect[]
  dominant: { titleJa: string; descJa: string }
}

const props = defineProps<{
  patron: Patron
  wonderThreshold: number
  dominantThreshold: number
}>()

const effect1 = computed(() => props.patron.local[0])
const effect2 = computed(() => props.patron.local[1])

// 単位が確認できていない効果は、素の「効果段階値」を1行だけ表示する
const effect2Rows = computed(() => {
  const d = effect2.value.display
  if (!d) return [{ label: '効果段階値', multiplier: 1, sign: '', unit: '' }]
  return d.rows
})

type ValueRow = { sign: string; multiplier: number; unit: string }
const formatValue = (row: ValueRow, scale: number) => row.sign + scale * row.multiplier + row.unit

// 「全住居」等の総称のみの対象は本文の説明と重複するため表示しない
const isGeneric = (targets: string[]) => targets.length === 1 && targets[0].startsWith('全')
</script>

<style scoped>
.patron-desc {
  margin: 0.5rem 0 1rem;
}
.patron-block {
  margin: 0.75rem 0;
  padding: 0.6rem 0.9rem;
  border-left: 3px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  border-radius: 0 6px 6px 0;
}
.patron-block.wonder {
  border-left-color: var(--vp-c-brand-1);
}
.block-label {
  font-weight: 600;
  font-size: 0.9em;
  margin-bottom: 0.25rem;
}
.block-body {
  line-height: 1.7;
}
.muted {
  color: var(--vp-c-text-2);
  font-size: 0.85em;
}
.milestone-table {
  margin: 0.5rem 0 0;
  font-size: 0.85em;
}
.milestone-table th,
.milestone-table td {
  text-align: center;
  white-space: nowrap;
}
.milestone-table tbody th {
  text-align: left;
  white-space: normal;
  min-width: 9em;
}
/* 縦向きの表はスマホだけで出す（959px は custom.css のモバイル判定と同じ） */
.milestone-tall {
  display: none;
}
@media (max-width: 959px) {
  .milestone-wide {
    display: none !important;
  }
  .milestone-tall {
    display: table !important;
    width: 100%;
  }
  /* 見出し（効果の名前）が長いので折り返してよい */
  .milestone-tall th {
    white-space: normal;
  }
  .milestone-tall td {
    min-width: 0;
  }
}
</style>
