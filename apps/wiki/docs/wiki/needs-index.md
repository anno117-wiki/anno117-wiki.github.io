---
title: 商品需要逆引き
description: Anno 117の商品がどの住民層・カテゴリで必要とされるかを逆引き検索。tier別の需要を一覧表示。
---

<script setup lang="ts">
import { ref, computed } from 'vue'
import { data } from './needs-index.data.ts'

const activeCategory = ref(data.categories[0])

const filtered = computed(() =>
  data.items.filter(item =>
    item.demands.some(d => d.category === activeCategory.value)
  )
)

function tierName(tier: string, region: string): string {
  return (data.tierLabels[region] ?? {})[tier] ?? tier
}

const TIER_CSS: Record<string, string> = {
  libertus:  'tier-lib',
  plebeian:  'tier-ple',
  equites:   'tier-equ',
  patrician: 'tier-pat',
  // アイギュプトは、住民層の低い順にラティウムと同じ色。5段階目だけ緑
  thresher:    'tier-lib',
  potter:      'tier-ple',
  priestess:   'tier-equ',
  scribe:      'tier-pat',
  gymnasiarch: 'tier-gym',
}
</script>

# 商品需要逆引き

住民が必要とする商品を、需要のカテゴリ別に分けた一覧です。公式のゲームデータから取り出しています（{{ data.items.length }}件）。

<div class="cat-tabs">
  <button
    v-for="c in data.categories"
    :key="c"
    :class="['tab-btn', { active: activeCategory === c }]"
    @click="activeCategory = c"
  >{{ data.categoryLabels[c] ?? c }}</button>
</div>

<table v-if="filtered.length" class="needs-table">
  <thead>
    <tr>
      <th>商品名</th>
      <th>需要住民層</th>
    </tr>
  </thead>
  <tbody>
    <tr v-for="item in filtered" :key="item.productGuid">
      <td>{{ item.productNameJa || item.productNameEn }}</td>
      <td>
        <span
          v-for="t in item.tiers"
          :key="t.region + t.tier"
          :class="['tier-badge', TIER_CSS[t.tier] ?? '']"
        >{{ tierName(t.tier, t.region) }}</span>
      </td>
    </tr>
  </tbody>
</table>

<style scoped>
.cat-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.tab-btn {
  padding: 6px 16px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 4px;
  cursor: pointer;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
}
.tab-btn.active {
  background: var(--vp-c-brand);
  color: white;
  border-color: var(--vp-c-brand);
}
.dark .tab-btn.active {
  color: var(--anno-night);
}
.needs-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
.needs-table th,
.needs-table td {
  border: 1px solid var(--vp-c-divider);
  padding: 6px 10px;
  text-align: left;
}
.needs-table th {
  background: var(--vp-c-bg-soft);
  font-weight: bold;
}
.needs-table tr:nth-child(even) td {
  background: var(--vp-c-bg-soft);
}
.en {
  color: var(--vp-c-text-2);
  font-size: 0.85rem;
}
.tier-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.78rem;
  margin-right: 4px;
  margin-bottom: 2px;
  background: var(--vp-c-bg-mute);
  border: 1px solid var(--vp-c-divider);
}
/* 明るい配色の札の色は、札の背景との明暗比が 4.5 以上になる濃さにする */
.tier-lib { border-color: #4b5563; color: #4b5563; }
.tier-ple { border-color: #1d4ed8; color: #1d4ed8; }
.tier-equ { border-color: #92400e; color: #92400e; }
.tier-pat { border-color: #7e22ce; color: #7e22ce; }
.tier-gym { border-color: #065f46; color: #065f46; }
.dark .tier-lib { border-color: #9ca3af; color: #9ca3af; }
.dark .tier-ple { border-color: #60a5fa; color: #60a5fa; }
.dark .tier-equ { border-color: #fbbf24; color: #fbbf24; }
.dark .tier-pat { border-color: #c084fc; color: #c084fc; }
.dark .tier-gym { border-color: #34d399; color: #34d399; }
</style>

## 関連データ

- [住民層](/wiki/population) — 住民層ごとの需要の全体像
- [生産チェーン・全商品一覧](/wiki/production-chains) — 分類ごとの全商品と、商品ごとの生産チェーン

## 関連ガイド

- [経済・収入最適化ガイド](/guide/economy-guide) — 需要充足による税収ボーナスの詳細
