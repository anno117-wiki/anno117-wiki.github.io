# サイト構造表（AI向けの地図）

目的: 新しいセッションの AI が、「どのページのデータが、どのファイルから、どのスクリプトで、どの元データから来るか」を探し回らずに分かるようにする。
作成: 2026-12-21（コードの参照から機械的に抽出して作成）。ファイルの追加・出力先の変更があったら更新する。
読む順: ①この表 → ②`CLAUDE.md`（決まり） → ③`docs-notes/handover-next-session.md`（今の状態）。決まり・落とし穴の説明はここに重複して書かず、そちらを見る。

## 1. 全体の流れ
```
_local/anno-official-data/（gitignore。Windows 開発PCのみ）  ← 元データ（公式 assets.xml など）
   -> tools/*.py（生成スクリプト）
   -> JSON（apps/wiki/docs/wiki/*.json、packages/shared/public/**）  ← Git 管理。ソースとしてコミットする
   -> VitePress（*.data.ts / *.vue が JSON を読む）と計算機（Vite）
   -> bun run build:site で docs/ に出力  ← 公開物。手で編集しない
```
- ビルドは必ず `bun run build:site`（wiki と計算機の両方）。終了時に `scripts/check-*.ts` が docs/ を検査する。
- 手順の順番: ソースをコミット -> build:site -> docs/ を別コミット。

## 2. ディレクトリ
| パス | 役割 |
|---|---|
| `apps/wiki/docs/` | VitePress の wiki。`guide/`（手書きのガイド）・`wiki/`（データページ）・`index.md`・`updates.md` |
| `apps/wiki/docs/.vitepress/config.ts` | nav・sidebar・メタ情報（449行） |
| `apps/wiki/docs/.vitepress/theme/` | `Layout.vue`（セクションナビ・計算機リンク補正・`labelStackTables`）・`custom.css`（モバイルは959px以下）・`index.ts`（コンポーネントのグローバル登録） |
| `apps/wiki/docs/.vitepress/components/` | Vue 部品（表・一覧・図）。大きな JSON を読む部品はグローバル登録しない |
| `apps/wiki/docs/.vitepress/data/updates.json` | 更新履歴（新しい順・先頭に追加） |
| `apps/calculator/src/` | 計算機。`ts/`（entry・tree-app・vue-app・modules）・`components/`・`css/theme.css` |
| `packages/shared/public/` | 計算機と wiki の共有データ。`productions/`（生産チェーン JSON・約91件）・`data/`（`items-full.json`・`items/{guid}.json`・`categories.json`・`manifest.json`）・`i18n/locales/{ja,en}.json`・`icons/`・`images/` |
| `tools/` | 生成スクリプト（`build-*.py`・`apply-*.py`）と assets.xml 読み取り部品（`assets_*.py`） |
| `scripts/` | ビルド・検査（`build-site.ts`・`data-freshness.ts`（生成データの依存表）・`check-regenerate.ts`（流し直しの差分確認）・`check-site/mobile/page-meta/updates-log/i18n-keys/calculator-data.ts`・`sync-shared-icons.ts`・`vite-items-bundle.ts`（計算機のアイテムを1ファイルにまとめる。`vite.config.ts` が使う）） |
| `tests/e2e/` | Playwright（計算機の E2E 5本） |
| `cf-worker/` | コメント機能の Cloudflare Worker |
| `docs/` | ビルド出力（公開物）。手で編集しない |
| `docs-notes/` | 引き継ぎ書・調査メモ。`handover-next-session.md` が最新状態 |
| `.claude/` | `skills/`（add-production-chain・mobile-check・ps5-capture・session-handover・site-analytics・anno-build-guard）・`agents/`・`hooks/` |

## 3. ページ別の構成（URL -> md -> 部品/ローダー -> JSON）
JSON は `apps/wiki/docs/wiki/` 直下（ローダーの `*.data.ts` と同じ場所）。`ja.json` は `packages/shared/public/i18n/locales/`、`list.json` は `packages/shared/public/productions/`。

| ページ | md | 部品・ローダー | 読む JSON |
|---|---|---|---|
| /wiki/items 他アイテム一覧 | `wiki/items.md` | `items.data.ts`・`items-format.ts`（効果文の整形・供給のまとめ）・`FilterBar.vue` | `items-full.json`（`packages/shared/public/data/`）・`item-source-kinds`・`item-source-owners`・`item-trade-chances`・`item-regions`・`item-target-buildings`・`item-target-pools`・`building-specs-list`・`buildings-effects`・`ja.json`・`list.json` |
| /wiki/item-detail アイテム詳細（`?guid=` で1件を表示。一覧の「詳細」ボタンから開く） | `wiki/item-detail.md` | `items.data.ts`・`items-format.ts` | 同上（`/wiki/items` と同じデータ） |
| /wiki/trader-items | `trader-items.md` | `items.data.ts`・`items-format.ts`・`trader-sort` | 同上 |
| /wiki/trader-stock | `trader-stock.md` | 同上 | 同上 |
| /wiki/buildings 建物効果 | `buildings.md` | `BuildingsTable.vue`・`buildings.data.ts` | `buildings-effects`・`buildings-aegyptus`・`building-specs-list`・`item-target-buildings`・`skill-bonuses-dlc03`・`ja.json` |
| /wiki/building-specs 建物データ | `building-specs.md` | `BuildingSpecsTable.vue` | `building-specs-list` |
| /wiki/production-chains・goods・regions | `production-chains.md`・`goods.md`・`regions.md` | `ProductionChainSvg.vue`・`GoodsProducers.vue`・`*.data.ts` | `list.json`・`goods-producers`・`regions-aegyptus`・`production-chains-aegyptus`・`chain-ratios`・`chain-ratios-aegyptus`・`ja.json` |
| /wiki/needs-index 商品需要逆引き | `needs-index.md` | `needs-index.data.ts` | `needs-index` |
| /wiki/residence-supply 生産1t当たりの住居数 | `residence-supply.md` | `ResidenceSupplyTable.vue` | `residence-supply` |
| /wiki/population 住民層 | `population.md` | （手書き。表中心） | なし |
| /wiki/patrons 信仰神 | `patrons.md` | `PatronDetail.vue`・`patrons.data.ts` | `patrons` |
| /wiki/splendor 輝き | `splendor.md` | `splendor.data.ts` | `splendor` |
| /wiki/city-status 街の状況 | `city-status.md` | `city-status.data.ts` | `city-status` |
| /wiki/techs 他スキルツリー7ページ | `techs*.md` | `SkillTreeBranch.vue`・`techs.data.ts`・`techGrid.ts`・`techFormat.ts` | `techs`・`tech-icons` |
| /wiki/quests クエスト一覧 | `quests.md` | `QuestList.vue` | `quests-list` |
| /wiki/ships 船データ | `ships.md` | `ShipsTable.vue` | `ships-list` |
| /wiki/praise 称賛一覧 | `praise.md` | `PraiseList.vue` | `praise-list` |
| /updates 更新履歴 | `updates.md` | `UpdateLog.vue`・`GitHistory.vue`（フッター先頭5件） | `.vitepress/data/updates.json` |
| /guide/* 14本 | `guide/*.md` | なし（`military-guide` のみ `CoinIcon`） | なし。**手書き**（DLC・経済・交易・軍事・研究・序盤・操作方法・パッチ情報・計算機の使い方など） |
| /calculator/ | （別アプリ） | `apps/calculator` | `productions/*.json`・`data/items-bundle.json`（ビルド時に `data/items/*.json` から作る）・`data/categories.json`・`i18n/locales` |
| 全ページのコメント欄 | — | `UserComments.vue`・`commentEntries.ts` | Cloudflare Worker（`cf-worker/`、GitHub Issues に保存） |

## 4. JSON -> 生成スクリプト -> 元データ
「元データを変えたら何をどの順に流すか」の正本は `scripts/data-freshness.ts`（build:site の [0/5] が警告する）。この表の入出力を変えたら、あちらも直す。
「元データ」の版: `v3.0.2-steam`（最新）・`v3.0.1-steam`・`v2.1`（古い）。いずれも `_local/anno-official-data/` 下。assets.xml の読み取りは `tools/assets_*.py`（`assets_resolver.py` が中心）。

| 出力 JSON | 生成スクリプト（実行順） | 元データ | 手書き・手編集 |
|---|---|---|---|
| `items-full.json` | `build-items-ja.py`（2.1用）-> `apply-items-v3.py` -> `normalize-item-quest-sources.py` | 2.1由来479件は Item Inspector 2.1（`v3.0.1-item-inspector/items-2.1.csv`）と v2.1 assets.xml。新61件・取得先・説明・覚醒条件は v3.0.2-steam assets.xml（`assets_items/item_effects/item_sources/item_conditions/quest_sources`） | `HEROIC_FIX`・`BOOST_NOTE`・`TARGET_FIX`・`SIGN_FIX` など（`apply-items-v3.py` 内）。効果文は「サイト独自の書き方」を正とする（assets の文言表は使わない） |
| `item-source-kinds/owners/trade-chances.json` | `build-item-source-kinds.py` | v3.0.2-steam（取得先・アイテム GUID の一覧とも。2026-12-21 に Planner のカタログから切り替え） | — |
| `item-target-buildings/pools.json` | `build-item-targets.py` | assets.xml | — |
| `item-regions.json` | `build-item-regions.py` | assets.xml | — |
| `data/items/{guid}.json`・`ja/en.json` の `specialists` | `build-calculator-items.py` | assets.xml + `items-full.json` | 流したら必ず差分を見てコミット |
| `buildings-effects.json` | `build-buildings-data.py`（v2.1）-> `apply-buildings-v301.py` -> `build-buildings-aegyptus.py` -> `apply-demand-tier.py` | v2.1 assets.xml ＋ official_master.csv | **手編集あり**（DLC02・`skillBonuses` 13件など）。再生成後は `apply-demand-tier.py` も |
| `buildings-aegyptus.json` | `build-buildings-aegyptus.py` -> `build-aegyptus-building-icons.py` | assets.xml（Planner 形式に合わせた部品） | — |
| `building-specs-list.json` | `build-building-specs.py` | v3.0.1-steam（`assets_building_ranges/sizes`・`.ifo` は v3.0.1） | `NOT_LISTED_GUIDS` など |
| `skill-bonuses-dlc03.json` | `build-skill-bonuses-dlc03.py` | assets.xml（`assets_techs`） | — |
| `techs.json` | `build-techs-dlc03.py`・`apply-skilltree-connections.py`・`apply-tech-repeatable.py` | assets.xml（`assets_techs`）。つながりは `_local/skilltree-full-data.json`（anno.land から収集） | DLC02の一部手編集 |
| `tech-icons.json` | `build-tech-icons.py` | RDA から取り出したアイコン | — |
| `patrons.json`（`otherFestivals` = 神以外の祭りの開始条件を含む） | `build-patrons-data.py`（v2.1）-> `build-patrons-dlc03.py`（assets_religion） | v2.1 / v3 assets.xml | `LOCAL2_DISPLAY`・`SPECIALS`・`PRODUCERS`（実機確認済みの値のみ） |
| `splendor.json` | `build-splendor-data.py` | v2.1 assets.xml | 実機確認の値 |
| `city-status.json` | `build-city-status-data.py`（v2.1）・`build-city-status-data-v3.py` | v2.1 / v3 assets.xml | — |
| `chain-ratios.json` | `build-chain-ratios.py` | v2.1 assets.xml | 炭焼き師のサイクルは実機値 |
| `chain-ratios-aegyptus.json`・`regions-aegyptus.json`・`production-chains-aegyptus.json` | `build-regions-aegyptus.py` -> `build-calc-aegyptus.py`（この順。calc が regions の出力を読み、list.json・ja/en.json も書き換える）・`build-chain-aegyptus.py` | v3 assets.xml（`assets_factories`・`assets_economy`） | — |
| `goods-producers.json` | `build-goods-producers.py` | assets.xml | 手書きの `PRODUCERS` |
| `needs-index.json` | `build-needs-index.py` | v3.0.2-steam assets.xml（`assets_economy`。効果を受けたときだけの需要は載せない） | — |
| `residence-supply.json` | `build-residence-supply.py` | v3.0.2-steam assets.xml（`assets_economy`・`assets_factories`）。アイコン名は `productions/` | 消費量の単位 t/min はユーザー確認（2026-12-31） |
| `population-aegyptus.json` | `build-aegyptus-needs.py`（住民層ページ用） | assets.xml | — |
| `quests-list.json` | `build-quests-data.py` -> `normalize-item-quest-sources.py` | annohead 3.0.2 の SQLite（構造・選択肢・報酬）＋ Planner の `quests.json`（依頼人・題名の一部）＋ assets.xml（効果の中身: `assets_quest_effects`・`quest_conditions.py`） | `EXCLUDED`・`HIDDEN_EFFECTS` |
| クエストの流れ図（SVG、ガイド内） | `build-quest-flow-nymphaeus.py`・`build-quest-flow-pandora.py` | 手で書いた値（元は annohead 3.0） | 手書き。SVG を手で直さずスクリプトを直す |
| `ships-list.json` | `build-ships-data.py` | v3.0.1-steam | 実機値 `MEASURED`・`MEASURED_SEA`（食い違うと止まる） |
| `praise-list.json` | `build-praise-data.py` | v3.0.1-steam | — |
| `productions/*.json`（計算機） | 公式 Anno117Calculator のデータ。アイギュプト分は `build-calc-aegyptus.py` | 公式計算機（第三者）・assets.xml | `list.json`・`item-compatibility.json` は手で保守する（作り直していた `generate-goods-list.ts`・`generate-items-list.ts` は流すと壊れるので 2026-12-21 に削除。足し方はスキル `add-production-chain` の手順3） |

## 5. assets.xml 読み取り部品（tools/assets_*.py）
`assets_resolver.py`（基盤。テンプレート既定値込みで読む）・`assets_texts.py`（日英の文言）・`assets_items.py`（アイテムの一覧）・`assets_item_effects.py`（効果文・神話効果）・`assets_item_sources.py`（取得先と確率）・`assets_item_conditions.py`（説明・覚醒条件）・`assets_quest_effects.py`・`assets_quest_sources.py`・`assets_effect_lines.py`・`assets_effects.py`・`assets_buildings.py`・`assets_building_ranges.py`・`assets_building_sizes.py`・`assets_techs.py`・`assets_religion.py`・`assets_city_status.py`・`assets_factories.py`・`assets_economy.py`。`compare-assets-vs-planner.py` は assets 版と Planner の突き合わせ用。
`lookup-name.py` はゲーム内の名前を日英で引くコマンド（`python tools/lookup-name.py "英語名か日本語の一部"`。受け答えや本文で名前を書く前に使う。版は `assets_texts.py` の `DATA_DIR`）。

## 6. 元データ（`_local/anno-official-data/`。Git 管理外）
`v3.0.2-steam/`（最新。assets.xml・texts・templates・properties）・`v3.0.1-steam/`・`v2.1/`・`v2.0.0.1/`・`v3.0.1-planner/`・`v3.0-planner/`・`v3.0.2-annohead/`・`v3.0-annohead/`・`v3.0.1-item-inspector/`・`v3.0.1-nihoel-calculator/`・`official_master.csv`（GUID -> 公式日英名）・`icons-archive/`。ほか `_local/skilltree-full-data.json`。**古い版は消さない・上書きしない**。

## 7. ビルドと検査
- `scripts/build-site.ts` の段階: [0/5] 生成物の鮮度確認（警告のみ。元データが生成物より新しいと、流すスクリプトの順を出す。依存表は `scripts/data-freshness.ts` の25組。単体では `bun scripts/data-freshness.ts`）-> 計算機のビルド -> wiki のビルド -> `.nojekyll` -> [5/5] `docs/` の自動検査（必須ファイル・sitemap・リンク・画像・計算機データ・翻訳キー・更新履歴・タイトルと説明文）。
- スマホ表示: `bun run check:mobile`（表を触ったら必須。iPhone 13 と `--device "Galaxy S8"`）。
- E2E: `tests/e2e/*.spec.ts`（計算機のみ）。
- Python の単体テスト: `bun run test:py`（`tools/tests/`。標準の unittest。手で書いた小さな辞書 `fake_resolver.py` で動くので `_local/` は要らない。抽選の確率・効果文の書き方・栄誉の殿堂の消去法）。
- 流し直しの差分確認: `bun run check:regenerate [ラベルの一部]`（開発PCのみ。依存表の生成スクリプトを流し、Git 管理の生成物の差分が0件かを見る。約3分半。未コミットの変更があると止まる。2026-12-21 に23組すべて差分0件。約6分。CRLF で書かれただけのファイルは数えない）。

## 8. 変更別の入口
- ガイドの文面: `apps/wiki/docs/guide/*.md`（日本語の整え方はスキル `japanese-humanizer`）。
- アイテムの効果・取得先・名前: `tools/apply-items-v3.py`（手の直しは同ファイルの定数）。表示の整形は `items-format.ts`。
- 建物の効果: `buildings-effects.json`（手編集あり。再生成は注意）。建物の数値（サイズ・範囲）: `build-building-specs.py`。
- 新しい生産チェーン: スキル `add-production-chain`。
- 新しい表: スマホ対応の方針は CLAUDE.md「モバイルCSS設計メモ」と引き継ぎ書「スマホの表」。
- 新しいパッチ: 引き継ぎ書「次のパッチ」。版ごとの新フォルダに元データを取り直す。
- 更新履歴: `.vitepress/data/updates.json` の先頭に追記（ユーザーに確かめてから）。

## 9. この表で未確認の点
- 各 `guide/*.md` と `wiki/*.md`（手書きの表）の数値の出どころは、全件たどっていない（手書きの数値は「ゲーム内データ」か実機値。`docs-notes/unverified-items.md` に未確認の一覧）。
- 計算機の `productions/*.json` 約91件の個別の由来。
- `compare-assets-vs-planner.py`・`build-dlc03-verify-sheet.py` など検証用スクリプトの個別の役割。
