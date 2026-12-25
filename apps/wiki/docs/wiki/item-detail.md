---
title: Anno 117 アイテム詳細｜効果・取得先の内訳
description: Anno 117（アノ117）の専門家・アイテムを1件ずつ詳しく見られるページです。効果・覚醒後の効果・対象・価格のほか、取引・契約・撃破ドロップ・祭りの取得先の内訳も、すべて日本語で確認できます。
---

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { withBase } from 'vitepress'
import { data } from './items.data.ts'
import { fmtText, fmtList, fmtPrice } from './items-format'
import { withFestivalGod, withFestivalGodInText } from './festival-gods'

const guid = ref('')
const ready = ref(false)
const item = computed(() => data.items.find(i => i.guid === guid.value) ?? null)

// 取得先の内訳。区分ごとに相手をすべて並べる（取引は、1回の取引でこのアイテムが出る確率も付ける）
const sourceGroups = computed(() => {
  const it = item.value
  if (!it) return []
  return data.sourceKinds
    .filter(kind => it.sourceOwners[kind]?.length)
    .map(kind => ({
      kind,
      owners: it.sourceOwners[kind].map(name => ({
        name: withFestivalGod(name),
        chance: kind === '取引' ? fmtChance(it.tradeChances[name]) : '',
      })),
    }))
})

function fmtChance(chance: number | undefined): string {
  return chance === undefined ? '' : `${(chance * 100).toFixed(2)}%`
}

onMounted(() => {
  guid.value = new URLSearchParams(window.location.search).get('guid') ?? ''
  ready.value = true
})
</script>

<p><a :href="withBase('/wiki/items')">← アイテム一覧にもどる</a></p>

<template v-if="ready && !item">

# アイテム詳細

アイテムが見つかりませんでした。[アイテム一覧](/wiki/items)で、アイテムの「詳細」ボタンを押して開いてください。

</template>

<template v-if="item">

<h1 class="item-detail-title">{{ item.nameJa }}<span v-if="item.caution" class="item-detail-badge" :title="item.caution">未確認</span></h1>

<div class="item-detail-table">
<table>
<tbody>
<tr><th>レアリティ</th><td>{{ item.rarityJa }}</td></tr>
<tr><th>分類</th><td>{{ item.nicheJa }}</td></tr>
<tr><th>地域</th><td>{{ item.regionLabels.join('／') }}</td></tr>
<tr><th>対象</th><td>
  <template v-if="item.targetLinks.length">
    <template v-for="(t, i) in item.targetLinks" :key="i">
      <a v-if="t.href && !t.href.startsWith('#')" :href="withBase(t.href)">{{ t.name }}</a>
      <span v-else>{{ t.name }}</span>
      <span v-if="i < item.targetLinks.length - 1">、</span>
    </template>
  </template>
  <template v-else>—</template>
</td></tr>
<tr><th>効果</th><td>{{ item.effects.length ? fmtList(item.effects) : '—' }}</td></tr>
<tr v-if="item.boostEffects.length || item.boostHint || item.boostCondition"><th>覚醒</th><td>
  <div v-if="item.boostHint">{{ item.boostHint }}</div>
  <div v-if="item.boostCondition">条件: {{ fmtText(item.boostCondition) }}</div>
  <div>{{ item.boostEffects.length ? fmtList(item.boostEffects) : '覚醒後の効果は未確認です' }}</div>
</td></tr>
<tr><th>価格</th><td>{{ fmtPrice(item) }}</td></tr>
</tbody>
</table>
</div>

## 取得先

<ul v-if="item.source.length">
  <li v-for="(s, i) in item.source" :key="i">{{ withFestivalGodInText(s) }}</li>
</ul>
<p v-else>取得先の情報はありません。</p>
<p v-if="item.sourceCaution">※内部名から独自に意訳した箇所を含むため、未確認です</p>

<template v-if="sourceGroups.length">

### 取得先の内訳

上で「多数の交易商・祭りからランダム入手」とまとめている項目の、元データの内訳です。確率の違いは区別していません。取引に付けた確率は、1回の取引でこのアイテムが出る確率です。

<div v-for="g in sourceGroups" :key="g.kind" class="item-detail-group">
  <h4>{{ g.kind }}（{{ g.owners.length }}件）</h4>
  <ul>
    <li v-for="o in g.owners" :key="o.name">{{ o.name }}<span v-if="o.chance" class="item-detail-chance">　{{ o.chance }}</span></li>
  </ul>
</div>

</template>

</template>

<style scoped>
.item-detail-title {
  margin-top: 8px;
}
.item-detail-badge {
  display: inline-block;
  margin-left: 8px;
  padding: 1px 6px;
  font-size: 11px;
  font-weight: 700;
  color: var(--anno-warn-text);
  background: var(--anno-warn-bg);
  border: 1px solid var(--anno-warn-line);
  border-radius: 4px;
  vertical-align: middle;
  cursor: help;
}
.item-detail-table table {
  display: table;
  width: 100%;
}
.item-detail-table th {
  width: 6em;
  white-space: nowrap;
  vertical-align: top;
}
.item-detail-table td {
  white-space: normal;
  word-break: break-word;
}
.item-detail-group h4 {
  margin: 16px 0 4px;
}
.item-detail-group ul {
  margin: 0;
  columns: 2;
  column-gap: 24px;
}
.item-detail-chance {
  color: var(--vp-c-text-2);
}
@media (max-width: 959px) {
  .item-detail-group ul {
    columns: 1;
  }
}
</style>
