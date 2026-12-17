---
title: 生産チェーン・全商品一覧
description: Anno 117の全商品を食料・建設資材・ファッション・文化・家庭・中間財・原材料の7分類で一覧表示。商品ごとの生産チェーン（必要建物・素材・生産時間）と対応地域を確認できる。
---

<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { withBase, useData } from 'vitepress'
import { data } from './production-chains.data.ts'
import ProductionChainSvg from '../.vitepress/components/ProductionChainSvg.vue'

const categoryLabels: Record<string, string> = {
  food: '食料',
  construction: '建設資材',
  fashion: 'ファッション',
  culture: '文化',
  household: '家庭',
  intermediate: '中間財',
  resource: '原材料',
}

const regionLabels: Record<string, string> = {
  Roman: 'ラティウム',
  Celtic: 'アルビオン',
  Egyptian: 'アイギュプト',
}

function regionText(regions: string[]): string {
  if (!regions || regions.length === 0) return '—'
  return regions.map((r) => regionLabels[r] ?? r).join(' / ')
}

function timeText(seconds: number): string {
  if (seconds < 60) return `${seconds}秒`
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return s === 0 ? `${m}分` : `${m}分${s}秒`
}

// SPA遷移直後はテーブルがまだ描画されておらずアンカーへスクロールできないため、
// 描画完了後に改めて該当行までスクロールする。
// テーブル版・カード版のうち画面幅に応じて表示されている方の要素へスクロールする
// 必要があるため、id直指定ではなくdata-anchorを両方に持たせて選別する。
const { hash } = useData()

function scrollToHash() {
  const target = decodeURIComponent(hash.value || '').replace(/^#/, '')
  if (!target) return
  // VitePress自身のページ遷移スクロール処理(nextTick内)と競合するため、
  // それより後に実行されるよう遅延させて上書きする。
  setTimeout(() => {
    const candidates = document.querySelectorAll(`[data-anchor="${CSS.escape(target)}"]`)
    for (const el of candidates) {
      if ((el as HTMLElement).offsetParent !== null) {
        el.scrollIntoView({ block: 'center' })
        return
      }
    }
  }, 100)
}

onMounted(scrollToHash)
watch(hash, scrollToHash)
</script>

# 生産チェーン・全商品一覧

Anno 117 で生産・消費される全商品の一覧です。食料・建設資材・ファッション・文化・家庭の商品には、生産チェーンを載せています。中間財と原材料は、ページの後ろにまとめています（石炭と金鉱石だけは、作れる建物ごとの建物効果も載せています）。
詳しい計算は[計算機](/calculator/)でできます。
ラティウム・アルビオン・アイギュプト地域別の商品分布は[地域別商品](/wiki/regions)にあります。

::: details この一覧の見方

- 各商品の生産に必要な建物・素材・時間をまとめています。
- 図の「×」の数字は、ブーストなしの100%効率で回すときの建物数の比率です（「石炭×」は、燃料用に必要な炭焼き師の数）。
- 石炭は1個あたり基本120秒で燃え尽きますが、スキル「大号令」（燃料の効率 +20%）と「鍛冶神の力」（+30%）を研究すると長持ちして、両方で180秒になります。その分、炭焼き師の数は図より少なくて済みます。
- アイギュプトで新しく作れる商品（DLC03）も載せています。計算機のボタンは、計算機の地域をアイギュプトにして開きます。象牙の小箱とコールは、作り方（建物）ごとにボタンが2つあります。
- 同じ素材を複数の建物で作れる場合（石炭は炭焼き師と炭鉱、金鉱石は金選鉱と金鉱）は、図に両方を並べています。並べた建物の数は、その建物だけで全量をまかなう場合の数です。

:::

<div v-for="cat in data.categories" :key="cat">

<h2>{{ categoryLabels[cat] ?? cat }}</h2>

<div class="chain-table-wrap">
<table>
<thead>
<tr><th>商品名</th><th>対応地域</th><th>生産時間</th><th>直接素材</th><th>計算機</th></tr>
</thead>
<tbody>
<tr v-for="entry in data.byCategory[cat]" :key="entry.id" :data-anchor="entry.id">
<td style="white-space:nowrap;">
  <img v-if="entry.icon" :src="withBase('/icons/goods-thumb/' + entry.icon + '.webp')" :alt="entry.nameJa" width="28" height="28" loading="lazy" style="width:28px;height:28px;vertical-align:middle;margin-right:6px;object-fit:contain;" />
  {{ entry.nameJa }}
</td>
<td>{{ regionText(entry.regions) }}</td>
<td>{{ timeText(entry.timeSeconds) }}</td>
<td>
  <template v-if="entry.variants.length > 1">
    <div v-for="v in entry.variants" :key="v.label" class="chain-variant">
      <strong>{{ v.label }}</strong>：{{ v.inputs.join('、') || '—' }}
      <ProductionChainSvg v-if="v.graph" :graph="v.graph" :title="v.label + 'の生産チェーン図を表示'" />
    </div>
  </template>
  <template v-else>
    {{ entry.inputs.join('、') || '—' }}
    <ProductionChainSvg v-if="entry.graph" :graph="entry.graph" />
  </template>
</td>
<td><span v-if="entry.calcLinks.length" class="calc-links"><a v-for="l in entry.calcLinks" :key="l.query" class="calc-link-btn" :href="withBase('/calculator/?' + l.query)" target="_blank" rel="noopener noreferrer">{{ l.label ? '開く（' + l.label + '）' : '開く' }}</a></span><span v-else>—</span></td>
</tr>
</tbody>
</table>
</div>

<div class="chain-card-list">
<div class="chain-card" v-for="entry in data.byCategory[cat]" :key="entry.id" :data-anchor="entry.id">
  <div class="chain-card-header">
    <img v-if="entry.icon" :src="withBase('/icons/goods-thumb/' + entry.icon + '.webp')" :alt="entry.nameJa" width="28" height="28" loading="lazy" class="chain-card-icon" />
    <span class="chain-card-name">{{ entry.nameJa }}</span>
    <span v-if="entry.calcLinks.length" class="calc-links"><a v-for="l in entry.calcLinks" :key="l.query" class="calc-link-btn" :href="withBase('/calculator/?' + l.query)" target="_blank" rel="noopener noreferrer">{{ l.label ? '計算機（' + l.label + '）' : '計算機で開く' }}</a></span>
  </div>
  <div class="chain-card-body">
    <div class="chain-card-meta">
      <span>{{ regionText(entry.regions) }}</span>
      <span>生産時間: {{ timeText(entry.timeSeconds) }}</span>
    </div>
    <template v-if="entry.variants.length > 1">
      <div v-for="v in entry.variants" :key="v.label" class="chain-variant">
        <div class="chain-card-row">
          <span class="chain-card-label">{{ v.label }} 直接素材:</span>{{ v.inputs.join('、') || '—' }}
        </div>
        <ProductionChainSvg v-if="v.graph" :graph="v.graph" :title="v.label + 'の生産チェーン図を表示'" />
      </div>
    </template>
    <template v-else>
      <div class="chain-card-row" v-if="entry.inputs.length">
        <span class="chain-card-label">直接素材:</span>{{ entry.inputs.join('、') }}
      </div>
      <ProductionChainSvg v-if="entry.graph" :graph="entry.graph" />
    </template>
  </div>
</div>
</div>

</div>

<div v-for="cat in data.otherCategories" :key="cat">

<h2>{{ categoryLabels[cat] ?? cat }}</h2>

<div class="chain-table-wrap">
<table>
<thead>
<tr><th>商品名</th><th>対応地域</th><th>作れる建物</th></tr>
</thead>
<tbody>
<template v-for="good in data.others[cat]" :key="good.id">
<tr :data-anchor="good.id">
<td style="white-space:nowrap;">
  <img v-if="good.icon" :src="withBase('/icons/goods-thumb/' + good.icon + '.webp')" :alt="good.nameJa" width="28" height="28" loading="lazy" style="width:28px;height:28px;vertical-align:middle;margin-right:6px;object-fit:contain;" />
  {{ good.nameJa }}
</td>
<td>{{ regionText(good.regions) }}</td>
<td><GoodsProducers v-if="good.producers" :producers="good.producers" /><span v-else>—</span></td>
</tr>
</template>
</tbody>
</table>
</div>

<div class="chain-card-list">
<div class="chain-card" v-for="good in data.others[cat]" :key="good.id" :data-anchor="good.id">
  <div class="chain-card-header">
    <img v-if="good.icon" :src="withBase('/icons/goods-thumb/' + good.icon + '.webp')" :alt="good.nameJa" width="28" height="28" loading="lazy" class="chain-card-icon" />
    <span class="chain-card-name">{{ good.nameJa }}</span>
  </div>
  <div class="chain-card-body">
    <div class="chain-card-meta"><span>{{ regionText(good.regions) }}</span></div>
    <GoodsProducers v-if="good.producers" :producers="good.producers" />
  </div>
</div>
</div>

</div>

<style scoped>
.chain-card-list {
  display: none;
}

@media (max-width: 959px) {
  .chain-table-wrap {
    display: none;
  }
  .chain-card-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin: 16px 0;
  }
}

.chain-card {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  overflow: hidden;
  background: var(--vp-c-bg);
}
.chain-card-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: var(--vp-c-bg-soft);
}
.chain-card-icon {
  width: 28px;
  height: 28px;
  object-fit: contain;
  flex-shrink: 0;
}
.chain-card-name {
  font-weight: 700;
  /* 名前は縮めずに、入りきらない計算機のボタンのほうを次の行へ回す */
  flex: 1 0 auto;
  min-width: 0;
  word-break: break-word;
}
.chain-card-body {
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.9rem;
}
.chain-card-meta {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  color: var(--vp-c-text-2);
  font-size: 0.85rem;
}
.chain-card-label {
  color: var(--vp-c-text-2);
  margin-right: 4px;
}
.chain-variant + .chain-variant {
  margin-top: 8px;
}
</style>

## 関連データ

- [商品需要逆引き](/wiki/needs-index) — その商品を欲しがる住民層

## 関連ガイド

- [序盤攻略・基本戦略](/guide/early-game-strategy) — 木材生産チェーンなど序盤の組み方
