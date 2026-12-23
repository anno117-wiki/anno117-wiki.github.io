<template>
  <div>
    <FilterBar class="bs-filters" :active-count="activeFilterCount">
      <template #main>
        <label><strong>建物名:</strong>
          <input type="text" v-model="selName" placeholder="建物名で検索" />
        </label>
      </template>
      <template #count>{{ filtered.length }} 件</template>
      <label><strong>地域:</strong>
        <select v-model="selRegion">
          <option value="">すべて</option>
          <option v-for="r in REGIONS" :key="r" :value="r">{{ r }}</option>
        </select>
      </label>
      <label><strong>分類:</strong>
        <select v-model="selCategory">
          <option value="">すべて</option>
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <label><strong>配置制限:</strong>
        <select v-model="selPlacement">
          <option value="">すべて</option>
          <option v-for="p in PLACEMENTS" :key="p" :value="p">{{ p }}</option>
        </select>
      </label>
      <button type="button" class="bs-reset" @click="resetFilters">リセット</button>
    </FilterBar>

    <div class="bs-table-wrap">
      <table>
        <thead>
          <tr>
            <th>建物</th>
            <th>地域</th>
            <th>サイズ</th>
            <th>範囲</th>
            <th>配置制限</th>
            <th>建設費</th>
            <th>維持費</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="b in filtered" :key="b.guid">
            <td class="bs-name-cell">
              <div class="bs-name">
                <img v-if="b.icon" :src="iconSrc(b)" alt="" width="28" height="28" loading="lazy" class="bs-icon" />
                <div>
                  <strong>{{ b.name }}</strong><br /><span class="bs-sub">{{ b.category }}</span>
                  <p v-if="b.note" class="bs-sub bs-note">{{ b.note }}<template v-if="b.noteLink"><a :href="withBase(b.noteLink.href)">{{ b.noteLink.text }}</a></template></p>
                </div>
              </div>
            </td>
            <td class="bs-nowrap"><span v-for="r in regionList(b)" :key="r" class="bs-region">{{ r }}</span></td>
            <td class="bs-nowrap">{{ sizeText(b) }}</td>
            <td class="bs-nowrap"><span v-for="line in radiusLines(b)" :key="line" class="bs-line">{{ line }}</span></td>
            <td>{{ placementText(b) }}<span v-if="b.unlockSkill" class="bs-sub bs-skill">スキル「{{ b.unlockSkill }}」で解放</span></td>
            <td class="bs-cost">
              <span v-if="b.constructionUnit" class="bs-sub">{{ b.constructionUnit }}</span>
              <BuildingCostList :costs="b.construction" />
            </td>
            <td class="bs-cost">
              <span v-if="b.maintenanceUnit" class="bs-sub">{{ b.maintenanceUnit }}</span>
              <BuildingCostList :costs="b.maintenance" />
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="bs-cards">
      <div v-for="b in filtered" :key="b.guid" class="bs-card">
        <div class="bs-card-header">
          <img v-if="b.icon" :src="iconSrc(b)" alt="" width="28" height="28" loading="lazy" class="bs-icon" />
          <div class="bs-card-title">
            <strong>{{ b.name }}</strong>
            <span class="bs-sub">{{ b.category }}・{{ regionText(b) }}</span>
          </div>
        </div>
        <dl class="bs-card-body">
          <div><dt>サイズ</dt><dd>{{ sizeText(b) }}</dd></div>
          <div><dt>範囲</dt><dd><span v-for="line in radiusLines(b)" :key="line" class="bs-line">{{ line }}</span></dd></div>
          <div><dt>配置制限</dt><dd>{{ placementText(b) }}<span v-if="b.unlockSkill" class="bs-sub bs-skill">スキル「{{ b.unlockSkill }}」で解放</span></dd></div>
          <div>
            <dt>建設費</dt>
            <dd>
              <span v-if="b.constructionUnit" class="bs-sub">{{ b.constructionUnit }}</span>
              <BuildingCostList :costs="b.construction" />
            </dd>
          </div>
          <div>
            <dt>維持費</dt>
            <dd>
              <span v-if="b.maintenanceUnit" class="bs-sub">{{ b.maintenanceUnit }}</span>
              <BuildingCostList :costs="b.maintenance" />
            </dd>
          </div>
        </dl>
        <p v-if="b.note" class="bs-sub bs-note bs-card-note">{{ b.note }}<template v-if="b.noteLink"><a :href="withBase(b.noteLink.href)">{{ b.noteLink.text }}</a></template></p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { withBase } from 'vitepress'
import specs from '../../wiki/building-specs-list.json'
import BuildingCostList from './BuildingCostList.vue'
import FilterBar from './FilterBar.vue'
import { keepListInView } from './keepListInView'

interface Cost { name: string; amount: number }
interface Building {
  guid: string
  name: string
  icon: string
  category: string
  regions: string[]
  width: number
  height: number
  radius: string
  placement: string[]
  construction: Cost[]
  maintenance: Cost[]
  constructionUnit?: string
  maintenanceUnit?: string
  note?: string
  noteLink?: { text: string; href: string }
  unlockSkill?: string
}

const REGIONS = ['ラティウム', 'アルビオン', 'アイギュプト']
const PLACEMENTS = ['農地', '氾濫原', '氾濫原限定', '川スロット', '山スロット']

const buildings = specs.buildings as Building[]
const categories = specs.categories as string[]

const selName = ref('')
const selRegion = ref('')
const selCategory = ref('')
const selPlacement = ref('')

const filtered = computed(() => {
  const name = selName.value.trim()
  return buildings.filter(b =>
    (!name || b.name.includes(name)) &&
    (!selRegion.value || b.regions.includes(selRegion.value)) &&
    (!selCategory.value || b.category === selCategory.value) &&
    (!selPlacement.value || b.placement.includes(selPlacement.value)),
  )
})

// 他のページから「#name=建物名」で開いたときは、その建物で絞り込んで表示する（アイテム一覧の「対象」のリンク）
onMounted(() => {
  const match = window.location.hash.match(/^#name=(.+)$/)
  if (!match) return
  try {
    selName.value = decodeURIComponent(match[1])
  } catch {
    // 壊れたURLは無視して、全件を表示する
  }
})

/** 建物名の検索欄以外で、条件を指定している欄の数（スマホの［絞り込み］に出す） */
const activeFilterCount = computed(() => [selRegion.value, selCategory.value, selPlacement.value].filter(Boolean).length)
// 一覧を下までスクロールして絞り込んでも、結果が画面の外に出ないようにする
watch([selName, selRegion, selCategory, selPlacement], () => nextTick(() => keepListInView('.bs-filters', '.bs-table-wrap, .bs-cards')))

function resetFilters(): void {
  selName.value = ''
  selRegion.value = ''
  selCategory.value = ''
  selPlacement.value = ''
}

// 建物のアイコン(表示用の小さい WebP)。生産施設は、ゲームでも生産品のアイコンを使っている
function iconSrc(b: Building): string {
  return withBase(`/icons/buildings-thumb/icon_3d_${b.icon}.webp`)
}
function sizeText(b: Building): string {
  return `${b.width}×${b.height}`
}
function regionText(b: Building): string {
  return b.regions.length === REGIONS.length ? '全地域' : b.regions.join('・')
}
// 表では地域を縦に並べて、列の幅を抑える
function regionList(b: Building): string[] {
  return b.regions.length === REGIONS.length ? ['全地域'] : b.regions
}
// 範囲は「効果 半径22タイル ／ 氾濫原 半径8タイル・必要量100」のように「／」でつなぐ。長いので、「／」のところで行を分ける
function radiusLines(b: Building): string[] {
  return (b.radius || '—').split('／').map((s) => s.trim())
}
function placementText(b: Building): string {
  return b.placement.length ? b.placement.join('・') : '—'
}
</script>

<style scoped>
.bs-filters label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
}
.bs-filters select,
.bs-filters input[type="text"] {
  min-width: 140px;
  padding: 5px 8px;
  font-size: 14px;
  color: var(--vp-c-text-1);
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
}
.bs-reset {
  padding: 5px 12px;
  font-size: 13px;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  cursor: pointer;
}
.bs-reset:hover {
  border-color: var(--vp-c-brand-1);
}

.bs-sub {
  font-size: 12px;
  color: var(--vp-c-text-2);
}
.bs-name {
  display: flex;
  align-items: center;
  gap: 8px;
}
/* 名前の列は、アイコン・余白・全角9文字分を下限にする。列が足りないときも、名前が隣の列へはみ出さず折り返す */
.bs-name-cell {
  min-width: 14em;
}
.bs-name > div {
  min-width: 0;
  overflow-wrap: anywhere;
}
.bs-icon {
  flex: none;
  width: 28px;
  height: 28px;
  object-fit: contain;
}
.bs-nowrap {
  white-space: nowrap;
}
/* 建物ごとの補足。名前の列が広がらないよう幅を抑える */
.bs-note {
  max-width: 15em;
  margin: 4px 0 0;
  line-height: 1.5;
}
.bs-region,
.bs-line {
  display: block;
}
/* 解放するスキルは、配置制限の下の行に出す */
.bs-skill {
  display: block;
}
.bs-table-wrap th {
  white-space: nowrap;
}
/* 列の左右の余白を詰めて、PCの幅（約980px）に収める。右端の列は、見切れないよう右に余白を広げる */
.bs-table-wrap th,
.bs-table-wrap td {
  padding-left: 12px;
  padding-right: 12px;
}
.bs-table-wrap th:last-child,
.bs-table-wrap td:last-child {
  padding-right: 24px;
}
/* 費用の欄は、資材が多い建物でも列が広がりすぎないよう、幅を抑えて折り返す */
.bs-cost {
  min-width: 9em;
  max-width: 15em;
}

.bs-cards {
  display: none;
}

@media (max-width: 1119px) {
  /* 表は約800pxの幅が要るので、これより狭いときはカード表示にする */
  .bs-table-wrap {
    display: none;
  }
  .bs-cards {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .bs-filters .filter-bar-more label,
  .bs-filters .filter-bar-more select {
    width: 100%;
  }
  /* 1行に縮めた欄では、検索欄の見出し（建物名:）を横に並べる */
  .bs-filters .filter-bar-main label {
    flex-direction: row;
    align-items: center;
  }
  .bs-filters .filter-bar-main input[type="text"] {
    min-width: 0;
  }
  .bs-card {
    /* 画面外のカードは描画を後回しにする（件数が多い一覧のスマホ表示を軽くする）。高さは実際の平均の目安 */
    content-visibility: auto;
    contain-intrinsic-size: auto 270px;
    border: 1px solid var(--vp-c-divider);
    border-radius: 8px;
    overflow: hidden;
  }
  .bs-card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: var(--vp-c-bg-soft);
  }
  .bs-card-title {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .bs-card-body {
    margin: 0;
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 0.9rem;
  }
  .bs-card-body div {
    display: flex;
    gap: 8px;
  }
  .bs-card-body dt {
    flex: none;
    min-width: 4.5em;
    color: var(--vp-c-text-2);
  }
  .bs-card-body dd {
    margin: 0;
  }
  .bs-card-note {
    max-width: none;
    margin: 0;
    padding: 0 12px 8px;
  }
}
</style>
