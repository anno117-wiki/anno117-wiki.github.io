---
title: 特定の取引相手から購入できるアイテム｜Anno 117
description: Anno 117（アノ117）の専門家アイテムのうち、取引できる相手が1人の交易商だけのものを、相手ごとに一覧で掲載。カエシリア・ウァレリア・コルヴィヌスなどから買えるアイテムの効果・対象・価格を日本語で確認できます。
---

<script setup lang="ts">
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { data } from './items.data.ts'
import { fmtList, fmtPrice } from './items-format'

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
</script>

# 特定の取引相手から購入できるアイテム

専門家のアイテムのうち、「取引」で買える相手が1人の交易商だけのアイテムです。そのアイテムがほしいときは、ここに載っている相手と取引します。全{{ total }}件を、相手ごとに分けています。

- 他の入手先（クエストの報酬・契約など）も持つアイテムを含みます。
- ウァレリアは、ラティウムとアイギュプトにそれぞれいるので、別の相手として分けています。
- カエシリアとの取引は、黒曜石で払います（価格の欄は黒曜石の枚数です）。
- 取引の相手は、ゲーム内データ（アップデート3.0.2）の交易商の品ぞろえと照合しています。全アイテムの絞り込みは[アイテム一覧](/wiki/items)で行えます。

<template v-for="g in groups" :key="g.trader">

## {{ g.trader }}（{{ g.items.length }}件）

<div class="stack-table">
<table>
<thead><tr><th>名前</th><th>レアリティ</th><th>分類</th><th>効果</th><th>対象</th><th>価格</th></tr></thead>
<tbody>
<tr v-for="item in g.items" :key="item.guid">
<td>{{ item.nameJa }}</td>
<td>{{ item.rarityJa }}</td>
<td>{{ item.nicheJa }}</td>
<td>{{ item.effects.length ? fmtList(item.effects) : '—' }}</td>
<td>
<template v-if="item.targetLinks.length">
<template v-for="(t, i) in item.targetLinks" :key="i"><a v-if="t.href" :href="withBase(t.href)">{{ t.name }}</a><span v-else>{{ t.name }}</span><span v-if="i < item.targetLinks.length - 1">、</span></template>
</template>
<template v-else>—</template>
</td>
<td>{{ fmtPrice(item) }}</td>
</tr>
</tbody>
</table>
</div>

</template>

## 関連データ

- [アイテム一覧](/wiki/items) — 全アイテムを入手先・相手・対象で絞り込めます
- [交易ガイド](/guide/trade-guide) — 交易商との取引のしかた
