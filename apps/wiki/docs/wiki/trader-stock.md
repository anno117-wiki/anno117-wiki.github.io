---
title: 交易商別取引アイテム｜Anno 117
description: Anno 117（アノ117）の交易商ごとに、取引で買える専門家アイテムを一覧で掲載。ディアナ・ウァレリア・コルヴィヌス・カエシリアなど交易商を選ぶと、効果・取引の確率・価格・同じアイテムを取引できる他の相手を日本語で確認できます。
---

<script setup lang="ts">
import { ref, computed } from 'vue'
import { data } from './items.data.ts'
import { fmtList, fmtPrice } from './items-format'

// 「取引」で買えるアイテムだけを取り出し、交易商ごとにまとめる（アイテムの多い順）
const tradeItems = data.items.filter((i) => (i.sourceOwners['取引'] ?? []).length > 0)
const traders = (() => {
  const count = new Map<string, number>()
  for (const item of tradeItems) for (const name of item.sourceOwners['取引']) count.set(name, (count.get(name) ?? 0) + 1)
  return [...count.entries()]
    .map(([name, n]) => ({ name, n }))
    .sort((a, b) => b.n - a.n || a.name.localeCompare(b.name, 'ja'))
})()

const selected = ref(traders[0]?.name ?? '')

// 並べ替え。選ぶと「高い順」、同じボタンをもう一度押すと「低い順」。同じ値のときは名前の五十音順
const RARITY_ORDER = ['ヒロイック', 'レジェンダリー', 'ユニーク', 'エピック', 'レア', 'アンコモン', 'コモン', 'クエストアイテム']
const SORTS = [
  { key: 'rarity', label: 'レアリティ順' },
  { key: 'chance', label: '確率順' },
  { key: 'price', label: '価格順' },
] as const
const sortKey = ref<(typeof SORTS)[number]['key']>('rarity')
const descending = ref(true)

function chooseSort(key: typeof sortKey.value): void {
  if (sortKey.value === key) descending.value = !descending.value
  else {
    sortKey.value = key
    descending.value = true
  }
}

type TradeItem = (typeof tradeItems)[number]
const rarityRank = (i: TradeItem) => RARITY_ORDER.indexOf(i.rarityJa) === -1 ? RARITY_ORDER.length : RARITY_ORDER.indexOf(i.rarityJa)
// 価格が無いものは最後にする。コインと黒曜石は元データの価格（コイン換算）で比べる
const priceValue = (i: TradeItem) => Number(i.price) || 0
const chanceValue = (i: TradeItem) => i.tradeChances[selected.value] ?? 0

const rows = computed(() => {
  const list = tradeItems.filter((i) => i.sourceOwners['取引'].includes(selected.value))
  const byName = (a: TradeItem, b: TradeItem) => a.nameJa.localeCompare(b.nameJa, 'ja')
  // 「高い順」の値の差（正なら a が後ろ）。レアリティは順位の小さい方が高い
  const diff: Record<string, (a: TradeItem, b: TradeItem) => number> = {
    rarity: (a, b) => rarityRank(a) - rarityRank(b),
    chance: (a, b) => chanceValue(b) - chanceValue(a),
    price: (a, b) => priceValue(b) - priceValue(a),
  }
  const sign = descending.value ? 1 : -1
  return [...list].sort((a, b) => sign * diff[sortKey.value](a, b) || byName(a, b))
})

/** 取引1回でそのアイテムが出る確率（元データは0〜1）。値が無いときは「—」 */
function fmtChance(chance: number | undefined): string {
  return chance === undefined ? '—' : `${(chance * 100).toFixed(2)}%`
}
/** 黒曜石の価格は、カエシリアとの取引のときだけ使う（他の相手との取引は、コインの価格） */
function priceFor(item: (typeof tradeItems)[number]): string {
  return fmtPrice(selected.value === 'カエシリア' ? item : { ...item, obsidianPrice: null })
}
/** 同じアイテムを取引できる、選んだ交易商以外の相手 */
function otherTraders(owners: string[]): string {
  const others = owners.filter((n) => n !== selected.value)
  return others.length ? others.join('、') : 'なし（この相手だけ）'
}
</script>

# 交易商別取引アイテム

交易商を選ぶと、その相手との取引で買える専門家アイテムを一覧できます。確率は、1回の取引でそのアイテムが出る確率です。

- 契約・祭り・敵の撃破ドロップなど、取引以外の入手先は含みません。
- ウァレリアは、ラティウムとアイギュプトにそれぞれいるので、別の相手として分けています。
- カエシリアとの取引は、黒曜石で払います（価格の欄は黒曜石の枚数です）。
- 取引の相手は、ゲーム内データ（アップデート3.0.2）の交易商の品ぞろえと照合しています。確率は Planner（3.0.1）のデータで、実機での確認はまだです。
- 1人の交易商だけが取り扱うアイテムは、[特定の取引相手から購入できるアイテム](/wiki/trader-items)にまとめています。

<div class="trader-tabs">
<button v-for="t in traders" :key="t.name" type="button" :class="{ active: t.name === selected }" @click="selected = t.name">{{ t.name }}（{{ t.n }}）</button>
</div>

## {{ selected }}（{{ rows.length }}件）

<div class="trader-tabs sort-tabs">
<span>並べ替え:</span>
<button v-for="s in SORTS" :key="s.key" type="button" :class="{ active: s.key === sortKey }" @click="chooseSort(s.key)">{{ s.label }}<template v-if="s.key === sortKey">（{{ descending ? '高い順' : '低い順' }}）</template></button>
</div>

<div class="stack-table">
<table>
<thead><tr><th>名前</th><th>レアリティ</th><th>分類</th><th>効果</th><th>確率</th><th>価格</th><th>他の取引相手</th></tr></thead>
<tbody>
<tr v-for="item in rows" :key="item.guid">
<td data-label="名前">{{ item.nameJa }}</td>
<td data-label="レアリティ">{{ item.rarityJa }}</td>
<td data-label="分類">{{ item.nicheJa }}</td>
<td data-label="効果">{{ item.effects.length ? fmtList(item.effects) : '—' }}</td>
<td data-label="確率">{{ fmtChance(item.tradeChances[selected]) }}</td>
<td data-label="価格">{{ priceFor(item) }}</td>
<td data-label="他の取引相手">{{ otherTraders(item.sourceOwners['取引']) }}</td>
</tr>
</tbody>
</table>
</div>

## 関連データ

- [アイテム一覧](/wiki/items) — 全アイテムを入手先・相手・対象で絞り込めます
- [特定の取引相手から購入できるアイテム](/wiki/trader-items) — 1人の交易商だけが取り扱うアイテム
- [交易ガイド](/guide/trade-guide) — 交易商との取引のしかた
