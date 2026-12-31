---
title: 生産1t当たりの住居数
description: Anno 117の生産建物1棟で住居何軒ぶんの需要を賄えるかを、商品と住民層ごとにまとめた早見表。ゲームの難易度「需要の消費」（低・普通・高・とても高い）に合わせて切り替えられます。
---

<script setup lang="ts">
import { ref } from 'vue'
import ResidenceSupplyTable from '../.vitepress/components/ResidenceSupplyTable.vue'
import data from './residence-supply.json'

// ゲームの難易度「需要の消費」。全部の表でまとめて切り替える
const level = ref(0)
</script>

# 生産1t当たりの住居数

生産建物1棟で、住居何軒ぶんの需要を賄えるかの早見表です。たとえば需要の消費が「低」なら、漁師小屋1棟のイワシでリベルトゥスの住居56軒ぶんになります。

- 生産性100%のときの軒数で、端数は切り捨てています。研究や専門家で生産性や消費量が変わる分は入っていません。
- 数えているのは最終工程の建物だけです。材料を作る建物は別に必要なので、[生産チェーン一覧](/wiki/production-chains)で工程を確かめてください。
- 商品は、住居で必要になる住民層の順に並べています。商品名の下の秒数は、建物の生産時間です。
- <sup>*</sup> が付いた軒数は、効果を受けたときだけ現れる需要です。
- 軒数はゲーム内データから計算した値です（未確認）。

<div class="rs-label">需要の消費（ゲームの難易度設定）</div>
<div class="rs-buttons" role="group" aria-label="需要の消費">
  <button
    v-for="(name, i) in data.levels"
    :key="name"
    type="button"
    :class="['tab-btn', { active: level === i }]"
    :aria-pressed="level === i"
    @click="level = i"
  >{{ name }}</button>
</div>
<div class="rs-buttons">
  <a class="tab-btn" href="#latium">ラティウム</a>
  <a class="tab-btn" href="#albion">アルビオン</a>
  <a class="tab-btn" href="#aegyptus">アイギュプト</a>
</div>

## ラティウム {#latium}

<ResidenceSupplyTable table="latium" :level="level" />

## アルビオン（ケルト） {#albion}

<ResidenceSupplyTable table="albion" :level="level" />

## アルビオン（ローマ文化） {#albion-roman}

<ResidenceSupplyTable table="albion-roman" :level="level" />

## アイギュプト {#aegyptus}

<ResidenceSupplyTable table="aegyptus" :level="level" />

## アイギュプト（ギリシャ・ローマ） {#aegyptus-greco-roman}

<ResidenceSupplyTable table="aegyptus-greco-roman" :level="level" />

<style scoped>
.rs-label {
  margin-top: 16px;
  font-size: 13px;
  font-weight: 700;
}
.rs-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 8px 0 12px;
}
.rs-buttons .tab-btn {
  padding: 6px 14px;
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 6px;
  font-size: 14px;
  font-weight: 400;
  text-decoration: none;
  color: var(--vp-c-brand-1);
  background: var(--vp-c-bg);
}
.rs-buttons .tab-btn.active {
  background: var(--vp-c-brand-1);
  color: var(--vp-c-bg);
}
.dark .rs-buttons .tab-btn.active {
  color: var(--anno-night);
}
</style>
