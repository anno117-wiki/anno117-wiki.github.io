<!-- 生産建物1棟で住居何軒ぶんかの表（1地域分）。データは tools/build-residence-supply.py が作る。
     大きめの JSON を読むので、グローバル登録せず、使うページで import する -->
<script setup lang="ts">
import { computed } from 'vue'
import { withBase } from 'vitepress'
import data from '../../wiki/residence-supply.json'

const props = defineProps<{
  /** 表のID（residence-supply.json の tables[].id） */
  table: string
  /** 難易度「需要の消費」の段階（0 が「低」） */
  level: number
}>()

const current = computed(() => {
  const found = data.tables.find(t => t.id === props.table)
  if (!found) throw new Error(`residence-supply.json に表がありません: ${props.table}`)
  return found
})

// 住民層が4つ並ぶ表は、狭い画面で名前が入りきらないので、折り返す位置を決めておく
const BREAKS: Record<string, string[]> = {
  リベルトゥス: ['リベル', 'トゥス'],
  プレブス: ['プレ', 'ブス'],
  エクィテス: ['エクィ', 'テス'],
  パトリキ: ['パト', 'リキ'],
}
const nameParts = (name: string) => BREAKS[name] ?? [name]
</script>

<template>
  <table class="rs-table">
    <colgroup>
      <col class="rs-name">
      <col v-for="t in current.tiers" :key="t">
    </colgroup>
    <thead>
      <tr>
        <th>商品</th>
        <th v-for="t in current.tiers" :key="t" class="rs-num">
          <template v-for="(part, i) in nameParts(t)" :key="i"><wbr v-if="i">{{ part }}</template>
        </th>
      </tr>
    </thead>
    <tbody>
      <template v-for="group in current.groups" :key="group.tier">
        <tr class="rs-group">
          <td :colspan="current.tiers.length + 1">{{ group.tier }}から</td>
        </tr>
        <tr v-for="good in group.goods" :key="good.name">
          <td>
            <div class="rs-item">
              <img :src="withBase('/icons/goods-thumb/' + good.icon + '.webp')" alt="" width="28" height="28" loading="lazy">
              <div>
                <span class="rs-good">{{ good.name }}</span>
                <span class="rs-time">{{ good.seconds }}秒</span>
              </div>
            </div>
          </td>
          <td v-for="(cell, i) in good.cells" :key="i" class="rs-num">
            <template v-if="cell">{{ cell.houses[level] }}<sup v-if="cell.buffOnly">*</sup></template>
            <span v-else class="rs-none">-</span>
          </td>
        </tr>
      </template>
    </tbody>
  </table>
</template>

<style>
/* 全ページ共通の表の指定(custom.css の .vp-doc table ...)に勝つよう、.vp-doc から書く */
.vp-doc table.rs-table {
  display: table;
  width: 100%;
  table-layout: fixed;
}
.vp-doc table.rs-table col.rs-name { width: 34%; }
.vp-doc table.rs-table tr > th,
.vp-doc table.rs-table tr > td {
  min-width: 0;
  padding: 6px 10px;
  vertical-align: middle;
  white-space: normal;
  word-break: keep-all;
  overflow-wrap: anywhere;
}
.vp-doc table.rs-table tr > th { font-size: 13px; }
.vp-doc table.rs-table tr > .rs-num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}
.vp-doc table.rs-table tr.rs-group > td {
  background: var(--vp-c-bg-soft);
  font-size: 13px;
  font-weight: 700;
}
.rs-table .rs-item { display: flex; align-items: center; gap: 8px; }
.rs-table .rs-item > div { min-width: 0; }
.vp-doc .rs-table .rs-item img { flex: none; width: 28px; height: 28px; margin: 0; object-fit: contain; }
.rs-table .rs-good { display: block; line-height: 1.35; word-break: normal; }
.rs-table .rs-time { display: block; font-size: 11px; line-height: 1.35; color: var(--vp-c-text-2); }
.rs-table sup { font-size: 11px; }
.rs-table .rs-none { color: var(--vp-c-text-2); }

@media (max-width: 959px) {
  .vp-doc table.rs-table col.rs-name { width: 38%; }
  .vp-doc table.rs-table tr > th,
  .vp-doc table.rs-table tr > td { padding: 5px 2px; }
  .vp-doc table.rs-table tr > th { font-size: 11px; line-height: 1.35; }
  .vp-doc table.rs-table tr > td { font-size: 14px; }
  .vp-doc table.rs-table tr.rs-group > td { font-size: 13px; padding-left: 6px; }
  .rs-table .rs-item { gap: 5px; }
  .vp-doc .rs-table .rs-item img { width: 22px; height: 22px; }
  .rs-table .rs-good { font-size: 13px; }
}
</style>
