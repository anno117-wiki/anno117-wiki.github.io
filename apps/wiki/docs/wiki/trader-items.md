---
title: 特定の取引相手から購入できるアイテム｜Anno 117
description: Anno 117（アノ117）の専門家アイテムのうち、取引できる相手が1人の交易商だけのものを、相手ごとに一覧で掲載。カエシリア・ウァレリア・コルヴィヌスなどから買えるアイテムの効果・対象・価格を日本語で確認できます。
---

<script setup lang="ts">
import { ref, computed } from 'vue'
import { withBase } from 'vitepress'
import { data } from './items.data.ts'
import { fmtList, fmtPrice } from './items-format'
import { SORTS, useTradeSort } from './trader-sort'

// 「取引」の相手が1人だけのアイテムを、相手ごとにまとめる（件数の多い順）
const groups = computed(() => {
  const byTrader = new Map<string, typeof data.items>()
  for (const item of data.items) {
    const owners = item.sourceOwners['取引']
    if (owners?.length !== 1) continue
    byTrader.set(owners[0], [...(byTrader.get(owners[0]) ?? []), item])
  }
  return [...byTrader.entries()]
    .map(([trader, items]) => ({ trader, items }))
    .sort((a, b) => b.items.length - a.items.length || a.trader.localeCompare(b.trader, 'ja'))
})
const total = computed(() => groups.value.reduce((n, g) => n + g.items.length, 0))

// 見ている交易商（件数の多い順の先頭から始める）
const selected = ref(groups.value[0]?.trader ?? '')
const current = computed(() => groups.value.find((g) => g.trader === selected.value) ?? { trader: '', items: [] })

/** 取引1回でそのアイテムが出る確率（元データは0〜1）。値が無いときは「—」 */
function fmtChance(chance: number | undefined): string {
  return chance === undefined ? '—' : `${(chance * 100).toFixed(2)}%`
}

const { sortKey, descending, chooseSort, sortItems } = useTradeSort(selected)
const rows = computed(() => sortItems(current.value.items))
</script>

# 特定の取引相手から購入できるアイテム

専門家のアイテムのうち、「取引」で買える相手が1人の交易商だけのアイテムです。そのアイテムがほしいときは、ここに載っている相手と取引します。全{{ total }}件です。交易商のボタンを選ぶと、その相手だけのアイテムを見られます。

- 他の入手先（クエストの報酬・契約など）も持つアイテムを含みます。
- ウァレリアは、ラティウムとアイギュプトにそれぞれいるので、別の相手として分けています。
- カエシリアとの取引は、黒曜石で払います（価格の欄は黒曜石の枚数です）。
- 取引の相手は、ゲーム内データ（アップデート3.0.2）の交易商の品ぞろえと照合しています。確率は Planner（3.0.1）のデータで、実機での確認はまだです。全アイテムの絞り込みは[アイテム一覧](/wiki/items)で行えます。

<div class="trader-tabs">
<button v-for="g in groups" :key="g.trader" type="button" :class="{ active: g.trader === selected }" @click="selected = g.trader">{{ g.trader }}（{{ g.items.length }}）</button>
</div>

## {{ current.trader }}（{{ current.items.length }}件）

<div class="trader-tabs sort-tabs">
<span>並べ替え:</span>
<button v-for="s in SORTS" :key="s.key" type="button" :class="{ active: s.key === sortKey }" @click="chooseSort(s.key)">{{ s.label }}<template v-if="s.key === sortKey">（{{ descending ? '高い順' : '低い順' }}）</template></button>
</div>

<div class="stack-table">
<table>
<thead><tr><th>名前</th><th>レアリティ</th><th>分類</th><th>効果</th><th>対象</th><th>確率</th><th>価格</th></tr></thead>
<tbody>
<tr v-for="item in rows" :key="item.guid">
<td data-label="名前">{{ item.nameJa }}</td>
<td data-label="レアリティ">{{ item.rarityJa }}</td>
<td data-label="分類">{{ item.nicheJa }}</td>
<td data-label="効果">{{ item.effects.length ? fmtList(item.effects) : '—' }}</td>
<td data-label="対象">
<template v-if="item.targetLinks.length">
<template v-for="(t, i) in item.targetLinks" :key="i"><a v-if="t.href" :href="withBase(t.href)">{{ t.name }}</a><span v-else>{{ t.name }}</span><span v-if="i < item.targetLinks.length - 1">、</span></template>
</template>
<template v-else>—</template>
</td>
<td data-label="確率">{{ fmtChance(item.tradeChances[selected]) }}</td>
<td data-label="価格">{{ fmtPrice(item) }}</td>
</tr>
</tbody>
</table>
</div>

## 関連データ

- [アイテム一覧](/wiki/items) — 全アイテムを入手先・相手・対象で絞り込めます
- [交易商別取引アイテム](/wiki/trader-stock) — 交易商ごとに、取引で買えるアイテムの一覧・確率・価格
- [交易ガイド](/guide/trade-guide) — 交易商との取引のしかた
