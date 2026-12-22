---
title: 信仰神
description: Anno 117の信仰神11柱の一覧と、神ごとの祭り。信仰値ごとの解放しきい値、崇拝の効果（炭鉱・金鉱・サイロなどの解放）、局所効果・高揚の効果をゲーム内データから整理。
---

<script setup lang="ts">
import { data } from './patrons.data.ts'

const wonderThreshold = data.thresholds.wonder
const dominantThreshold = data.thresholds.dominant
const byId = Object.fromEntries(data.patrons.map((p: any) => [p.id, p]))
// 生産アップの段階: 8柱共通（マルスの値）とアイギュプトの3柱（イシス・バステトの値）を、しきい値の和集合で1つの表にする
const commonSteps = new Map<number, number>(data.patrons[0].local[0].milestones)
const aegyptusSteps = new Map<number, number>(byId.isis_bastet.local[0].milestones)
const productivityRows = [...new Set([...commonSteps.keys(), ...aegyptusSteps.keys()])]
  .sort((a, b) => a - b)
  .map((devotion) => ({ devotion, common: commonSteps.get(devotion), aegyptus: aegyptusSteps.get(devotion) }))
// 神に結びつかない祭り（属性・戦争・記念碑）の開始条件
const attributeFestivals = data.otherFestivals.filter((f: any) => f.kind === 'attribute')
const eventFestivals = data.otherFestivals.filter((f: any) => f.kind !== 'attribute')
const fmtSteps = (steps: number[]) => steps.map((n) => n.toLocaleString('en-US')).join('、')
</script>

# 信仰神

島の祭神を決めると信仰が貯まり、信仰値に応じて生産アップや新しい建物の解放といった効果がもらえます。
炭鉱・金鉱・サイロが使えるようになるのも、信仰神の効果です。

## 信仰のしくみ

- 島の祭神を選ぶと、その島の信心（Belief）から時間をかけて信仰が貯まります。祭神を選ぶには信心が1以上必要です。
- <strong>祭神を変えると、その島の信仰は0にリセット</strong>されます。
- 島ごとの信仰（局所効果）と、全島の信仰を合計した世界の信仰（祈りの効果・崇拝の効果・高揚の効果）があります。
- 世界の信仰は、複数の島で同じ神を祭神にしていれば合算されます。
- 祭壇の範囲は、アップデート3.0の公式パッチノートでは「すべて22タイルに揃った」とされています。レプリカのスフィンクスの祭壇は、実機で砂利道25タイルでした（ゲームのデータでは27）。ウルカヌスの祭壇は、実機（アイギュプト・砂利道）で19タイルでした（ゲームのデータでは20。アルビオン専用のウルカヌスの祭壇はデータで22（未確認））。各祭壇の範囲は[建物データ](/wiki/building-specs)にあります。

## 解放のしきい値

| 世界の信仰 | 解放されるもの |
|---|---|
| {{ data.thresholds.shrine.toLocaleString() }} | 祈りの効果（その神の祭壇を建てられるようになる） |
| {{ data.thresholds.wonder.toLocaleString() }} | 崇拝の効果（新しい建物などの解放）。どの神でも、信仰が足りていれば解放できます |
| {{ data.thresholds.dominant.toLocaleString() }} | 高揚の効果（高位祭神）。しきい値を超えた神のうち、信仰が最も多い1柱だけが高揚の効果を発動します |

解放したあとで信仰が4,000を下回ると、アイコンはグレーになりますが、効果はそのまま続きます。<strong>3,500以下になると効果が解除され</strong>、そのときコメントが出ます。祈りの効果も同じ仕組みで、1,000を下回るとアイコンがグレーになっても効果は続き、<strong>800以下になると「祭壇が再びロックされた」と通知が出て、再びロックされます</strong>。

## 崇拝の効果の一覧

世界の信仰が {{ wonderThreshold.toLocaleString() }} に達すると解放されます。

<table>
<thead><tr><th>神</th><th>解放される効果</th></tr></thead>
<tbody>
<tr v-for="p in data.patrons" :key="p.id">
<td><a :href="'#' + p.id">{{ p.nameJa }}</a></td>
<td>{{ p.wonder.descJa }}</td>
</tr>
</tbody>
</table>

## 生産アップの効果段階

各神の局所効果1（生産アップ系）は、島の信仰値が下のしきい値を超えるたびに段階が上がります。アイギュプトの3柱（イシス・バステト、セベク、トト・トリスメギストス）は、ほかの8柱と段階が違います。

<div class="wrap-head">
<table>
<thead><tr><th>信仰値</th><th>8柱共通</th><th>アイギュプト3柱</th></tr></thead>
<tbody>
<tr v-for="row in productivityRows" :key="row.devotion">
<td>{{ row.devotion.toLocaleString() }}</td>
<td>{{ row.common === undefined ? '—' : '+' + row.common + '%' }}</td>
<td>{{ row.aegyptus === undefined ? '—' : '+' + row.aegyptus + '%' }}</td>
</tr>
</tbody>
</table>
</div>

「—」は、その信仰値では段階が上がらないことを表します。どちらも10%刻みで上がり、8柱は全15段階で最大+150%、アイギュプトの3柱は全17段階で最大+170%になります。

## マルス {#mars}

<PatronDetail :patron="byId.mars" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## ケレース {#ceres}

<PatronDetail :patron="byId.ceres" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## ネプトゥーヌス {#neptune}

<PatronDetail :patron="byId.neptune" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## メルクリウス・ルグス {#mercury}

<PatronDetail :patron="byId.mercury" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## エポナ {#epona}

<PatronDetail :patron="byId.epona" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

### サイロ（崇拝の効果で解放）

サイロは、牧場に取り付けて生産を増やすモジュールです。小麦を与えると、その牧場の生産量がアップします。

- <strong>効果のある施設</strong>：羊牧場・養豚場・馬ブリーダー（ラティウム・アルビオン共通）。オーロックス牧場・馬追い（ポニー）・養蜂場には使えません。
- <strong>アイギュプト</strong>：アイギュプト用のサイロ（建設に泥レンガを使う）があり、ラクダ牧場・羊牧場・サンガ牛牧場・馬ブリーダーに使えます。
- <strong>設置場所</strong>：対象の牧場の横に置きます。範囲内に倉庫も必要です。
- <strong>必要な品物</strong>：小麦を5分（300秒）ごとに1個。貯蔵は5個までで、小麦が足りなくなると「サイロの小麦が不足している」と表示されます。
- <strong>効果</strong>：牧場の生産性が +100% になり、さらに3サイクルごとに同じ商品が +1個 増えます。この2つの効果は重複します。

## ケルヌンノス {#cernunnos}

<PatronDetail :patron="byId.cernunnos" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## ミネルヴァ {#minerva}

<PatronDetail :patron="byId.minerva" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## ウルカヌス {#vulcan}

DLC01「灰の予言」で追加された神です。

<PatronDetail :patron="byId.vulcan" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## イシス・バステト {#isis_bastet}

DLC03「デルタの夜明け」で追加された神です。

<PatronDetail :patron="byId.isis_bastet" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## セベク {#sobek}

DLC03「デルタの夜明け」で追加された神です。

<PatronDetail :patron="byId.sobek" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## トト・トリスメギストス {#thoth}

DLC03「デルタの夜明け」で追加された神です。

崇拝の効果は「トトの書」で、図書館の範囲内の生産が20%上がります。

局所効果2「錬金術」は、島の知識に応じて収入と名声が増える効果です。ゲーム内の日本語の説明は「収入に応じて知識を得る」と逆向きに読めますが、英語版の説明と効果のアイコンでは、増えるのは収入と名声です。

<PatronDetail :patron="byId.thoth" :wonder-threshold="wonderThreshold" :dominant-threshold="dominantThreshold" />

## 祭り

神を祭神にして信仰を貯めると、その神の祭りを開けます。祭りの開始に必要な信仰は、どの祭りも250です。信仰されているのが1つの島だけでも、祭りは開けます。開催期間は4時間です。祭りを始めるときは、資金を出すか、下の商品のどれかを出します。必要な量は、街の発展段階や商品の価値で変わります。

- アップデート3.0から、必要な商品は商品の価値で決まります。安い商品は多く、高い商品は少なく必要です。終盤の祭りの費用は、50,000デナリウスから25,000デナリウスに下がりました。
- 同じく3.0で、祭りを自動で承認するオプション（ゲームオプション）が加わりました。祭りの総督の決定では、費用の商品を今どれだけ持っているかが表示されます。
- アップデート2.0で、祭りの頻度が下がりました。
- 変更点の一覧は[アップデート・パッチ情報](/guide/patch-notes)にあります。

<div class="stack-table">
<table>
<thead><tr><th>祭り</th><th>神</th><th>出せる商品</th><th>説明</th></tr></thead>
<tbody>
<tr v-for="f in data.festivals" :key="f.guid">
<td>{{ f.nameJa }}</td>
<td>{{ f.patron }}</td>
<td>{{ f.goods.join('、') }}</td>
<td>{{ f.descJa }}</td>
</tr>
</tbody>
</table>
</div>

祭りを開くと、その神にちなんだ施設の生産などが一時的に上がります。効果の数値は載せていません。

### 神以外の祭りの開始条件

神に結びつかない祭りは、島の属性・戦争・記念碑のイベントで始まります。どの祭りも開催期間は4時間です。

属性の祭りは、島の属性の値が下の「段階の値」に達すると始まる、というのがゲーム内データの設定です。値はゲーム内データの数字そのままで、画面に出る数値との対応は未確認です。同じ値に達したときに毎回始まるのか、間隔や確率があるのかも未確認です。段階の値は、地域ごとに違います。

<div class="stack-table">
<table>
<thead><tr><th>祭り</th><th>属性</th><th>ラティウム</th><th>アルビオン</th><th>アイギュプト</th></tr></thead>
<tbody>
<tr v-for="f in attributeFestivals" :key="f.guid">
<td>{{ f.nameJa }}</td>
<td>{{ f.attribute }}</td>
<td>{{ fmtSteps(f.thresholds['ラティウム']) }}</td>
<td>{{ fmtSteps(f.thresholds['アルビオン']) }}</td>
<td>{{ fmtSteps(f.thresholds['アイギュプト']) }}</td>
</tr>
</tbody>
</table>
</div>

戦争と記念碑の祭りは、次のときに始まります。

<div class="stack-table">
<table>
<thead><tr><th>祭り</th><th>始まるとき</th></tr></thead>
<tbody>
<tr v-for="f in eventFestivals" :key="f.guid">
<td>{{ f.nameJa }}</td>
<td>{{ f.kind === 'war' ? '戦争に勝利したとき' : f.monument + 'のイベントを始めたとき' }}</td>
</tr>
</tbody>
</table>
</div>

## 関連データ

- [スキルツリー・社会](/wiki/techs-civic) — 信仰に関わるスキル
- [モニュメントの輝き](/wiki/splendor) — 競馬場・円形闘技場の「輝き」ランク

## 関連ガイド

- [経済・収入最適化ガイド](/guide/economy-guide) — 信仰神による経済バフのまとめ
- [DLC01・灰の予言](/guide/dlc01-ashes-of-prophecy) — 新しい祭神ウルカヌスと炭鉱の解放
