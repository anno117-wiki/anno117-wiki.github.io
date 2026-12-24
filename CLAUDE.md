# Anno 117 統合Wikiプロジェクト

## セッション開始時【MUST】
- `docs-notes/handover-next-session.md` があれば**最初に読む**（前回からの引き継ぎ。残課題・未コミット分・注意点）。
- ページ・データ（JSON）・生成スクリプト・元データの対応を探すときは `docs-notes/site-structure-map.md`（AI向けの構造表）を先に読む。ファイルの追加や出力先の変更をしたら、この表も更新する。
- 完了済み作業の記録は `docs-notes/handover-archive.md`。開始時には読まず、必要な節だけ引く。
- 作業を始める前に `git pull` で最新を取り込む（PCとスマホ（クラウド）の両方から作業するため。取り込み忘れると push が弾かれ、`docs/` の衝突の解消とビルドのやり直しが要る）。

### セッション体制
- **単独セッションが基本**。役決めや peer 通信は行わず、調査・実装・ビルド・コミットまで1セッションで行う。
- 並列（家老・侍・忍者・隠密）で動かすのは、セッション名が役名のとき（`claude --name 役名` か `/rename 役名`。フック `.claude/hooks/role-startup.js` が知らせる）、ユーザーが `prompts/startup-auto.md` の起動プロンプトを貼ったとき、または並列と明言したときだけ。そのときは同ファイルの手順に従い、`docs-notes/roles/` の自分の役の定義を読む。並列では同一ファイルの競合に注意する。

### 作業環境
- 主な環境は Windows の開発PC（`SHELL` は **Git Bash**。BashツールもPowerShellツールも利用可。迷わず実行する）。
- 実機（PS5）の画面で確かめる場面では、スキル `ps5-capture`（PS Remote Play のウィンドウを撮る。大量の画面は連写モード）を使えるとユーザーに提案する。ユーザーがスクショを貼ったときも、次から撮れることを伝える。
- クラウド（Linux）のセッションでも作業できる。違い: `_local/`（公式ゲームデータ）と `docs-notes/research-*.md` は無い／本番サイトには直接アクセスできない（デプロイは GitHub の Actions の結果で確かめる）／ビルド後に `docs/` の画像が消えていないかを `git status` で見る（引き継ぎ書「ビルド」節）／**クローンが浅い（`git rev-parse --is-shallow-repository` が true）ときは、`build:site` の前に `git fetch --depth=2000 origin master` で履歴を取り寄せる**（sitemap の最終更新日を git の履歴から作るため、浅いと古いページまで最新の日付になる）。

## 概要
Anno 117（PS5/Steam）の日本語攻略Wiki（表示名「Anno 117攻略Wiki」）と生産チェーン計算機を統合したWebサイト。GitHub Pages で公開（`anno117-wiki/anno117-wiki.github.io`、master ブランチの `docs/`）。
計算機は anno-calculator公式（GitHub: agentquackyt/Anno117Calculator）のデータを活用。

## 技術スタック・構成
- Bun（実行・パッケージ管理）／TypeScript／Vue 3／Vite／VitePress（wiki）／Playwright（E2E・スマホ表示の確認）／Python（`tools/` のデータ生成）／Cloudflare Worker（コメント機能、`cf-worker/`）
- **Capacitor・Tailwindは未導入**（標準CSS: 計算機は `apps/calculator/src/css/theme.css`、wiki は `apps/wiki/docs/.vitepress/theme/custom.css`）
- `apps/wiki/`（VitePress の wiki）／`apps/calculator/`（計算機）／`packages/shared/`（共通データ・アイコン）／`docs/`（ビルドした公開物。手で編集しない）／`tools/`（データ生成）／`scripts/`（ビルドと検査）

## 言語ルール【絶対順守】
- **内部キー（フォルダ名・ID・変数）**: すべて英語
- **表示テキスト**: wiki は日本語のみ（英語化は2026-09-20に中止）。計算機は日英切替があり、日本語切替→全て日本語、英語切替→全て英語
- **ゲーム内の名前**（商品・建物・住民層・専門家・DLC など）を受け答えや本文に書くときは、自分で訳さず `python tools/lookup-name.py "英語名か日本語の一部"` で引いた公式の日本語名を使う。見つからなければ英語のまま書いて「未確認」と添える。クラウドでは `_local/` が無いので、サイトのデータにある名前を使う

## 配信規約【重要】
- wiki = `/`（ルート）、calculator = `/calculator/`、GitHub Pages `docs/`
- fetchパスは `import.meta.env.BASE_URL` プレフィックス必須（絶対パス禁止）

## 禁止事項
- 情報源不明の数値をタグなしで記載する
- 公式由来のデータ（計算機の productions/*.json など）の形式を、不整合を直す目的以外で独自に変える
- 大きなファイル（assets.xml など）を複数のサブエージェントや並列処理で同時に扱う（重複読み込みで効率が落ちるため）
- 絶対fetchパス（`/i18n/...` 等）を新しく足す

## 現在の状態（2026-12-10）
- v1.0 を2026-06-30に公開済み（git tag `v1.0`）。今は**運用フェーズ**。過去の経緯は `git log` と `docs-notes/handover-archive.md` を見る
- ゲームはアップデート3.0・DLC03（デルタの夜明け、2026-11-05配信）、パッチ3.0.1、ホットフィックス3.0.1.1（2026-11-20）、アップデート3.0.2（2026-12-10）まで対応済み。数値はゲーム内データが元で、実機との照合が済んでいないものは本文に「未確認です」と書く（一覧は `docs-notes/unverified-items.md`、照合シートは `docs-notes/dlc03-verify-sheet.md`）
- 数値は公式データと実機(PS5)確認が元で、食い違えば実機を優先する
- 主な作業: データ（assets.xml）から載せられる情報の拡充（クエスト一覧・称賛一覧・船データなど）、計算機の改善、データの検証と更新、スマホでの見やすさ、ガイドの加筆
- 直近の任務・保留・注意点は引き継ぎ書に書く。このファイルには長く変わらない決まりだけを置く

## モバイルCSS設計メモ
- 縦向きモバイル: `@media (max-width:768px)` in theme.css（計算機）
- 横向きスマホ全機種(SOG15含む): `@media (orientation:landscape) and (max-height:500px) and (max-width:1024px)` — ボトムシート+生産チェーン表示を含む
- WIKIモバイル: `@media (max-width:959px)` in custom.css。PC（960px以上）の表示は変えない
- セクションナビ: Layout.vue `onContentUpdated` DOM直接挿入（Teleport廃止）
- 計算機リンク: Layout.vue `fixCalculatorLinks()` でSPAルーター横取り回避
- 表（2026-11-12）: スマホでは表を横にはみ出させない。列の多い表は `<div class="stack-table">` で囲みカード表示（custom.css モバイル節(5)・Layout.vue `labelStackTables()`）、見出しが長い表は `<div class="wrap-head">`。数値の多い表はPC用/スマホ用の2表をCSSで切替、絞り込み付きの一覧は部品内にカード表示。確認は `bun run check:mobile`（スキル `mobile-check`）。詳細は引き継ぎ書の「スマホの表」

## 公式ゲームデータ（最重要資産）
- `_local/anno-official-data/`（gitignore・未追跡。Windows の開発PCにだけある）
- **最新の一次ソース: `v3.0.2-steam/`**（PC版（Steam）から RDA 展開した完全な assets.xml・texts_japanese/english・templates・properties。2026-12-10）。`tools/assets_resolver.py` で既定値込みで読める。建物サイズの `.ifo` だけは `v3.0.1-steam/` のものを使う。RDA 展開は `_local/tools/RdaConsole`（アイコンや建物の占有マスも取れる。手順は引き継ぎ書の「Steam版 assets.xml の抽出」節）
- 古い版は版ごとのフォルダ（`v2.0.0.1/` `v2.1/`、Planner・annohead・Item Inspector 由来の `v3.0*`）に残してある。`official_master.csv`（GUID→公式日英名、30,719件）と軽量参照 `buildings-data.json` / `game-data.json` も同じ場所
- スクリプトは `tools/` の `build-*.py`（建物・商品・クエスト・称賛・船など。`assets_*.py` が共通部品）。どれをどの順に流すかは引き継ぎ書を見る
- 次のパッチでは版ごとの新フォルダを作って取り直す。**古い版は消さない・上書きしない**

## 配信などの文字起こし
- 音声認識モデル faster-whisper large-v3-turbo は、開発PCの `C:\Users\kojif\.cache\huggingface\hub\models--mobiuslabsgmbh--faster-whisper-large-v3-turbo` に残してある。**今後の文字起こしで使うので消さない**（`faster-whisper` 本体は常設していないので、使うときに用意する）
- 起こしと調査メモは `_local/research/` に置く。配信の転載になるので起こしは公開しない。固有名詞は聞き違いがある

## 制作の基本行動【MUST】
1. CLAUDE.mdは200行以内。超える場合は要約または分離
2. 1ファイル1責務、処理を詰め込みすぎない
3. 変更前に影響範囲を説明
4. エラー処理を必ず追加
5. エラー調査はサブエージェント（investigator）を使用
6. ビルド可否は必ず実コマンド出力で確認（目視「成功」報告禁止）
7. 環境依存文字を受け答えでは使用しない
8. 表を新しく作った・表の列や中身を変えた・表まわりのCSSを変えたときは、スキル `mobile-check`（`bun run check:mobile`）でスマホ表示を確かめる。iPhone 13（390px）と Galaxy S8（360px）の両方ではみ出しが0件になってからコミットする
9. サイトの見た目や内容が変わったら、更新履歴 `apps/wiki/docs/.vitepress/data/updates.json` の先頭に1件追記する（ユーザーに確かめてから）
10. サイトの文言を直すとき・新しく書くときは、スキル `japanese-humanizer` で文面を整えてから載せる（ですます調の軽い口語体。2026-12-18に全ページへ適用済み）。数値・固有名詞・表の中身・リンク・「未確認です」の注記は変えない。パッチ内容の記録（`patch-notes.md`）や実機・データ由来の事実の文は、意味を変えない保守的な直しに留める
11. ユーザーに選んでもらう場面（方針の分岐・push の可否など）では、「どちらか選んでください」と文で頼まず、選択肢の形（AskUserQuestion）で聞く。選択肢の説明には、選んだときに何が起きるかを書く

## ビルドと公開の手順
- **ビルドは必ず `bun run build:site`**（`bun run build` は計算機のみ・wikiが docs/ から消える）
- build:site は最初に、一次データより生成物が古くないか確かめる（`[0/5]`。警告のみで止まらない。警告が出たら該当の生成スクリプトを流し直すか検討する）。最後に `docs/` を自動検査する（必須ファイル・sitemap・サイト内リンク・Git登録済み画像の減少・計算機のデータとそれが指す画像・計算機の翻訳キー・更新履歴の中身・各ページのタイトルと説明文。`scripts/check-*.ts`）。`[5/5]` が OK で終わったのを実出力で確かめてからコミット。検査だけなら `bun run check:site`
- コミットは「ソースを先にコミット → `build:site` → `docs/` を別にコミット」の順にする（sitemap の最終更新日がソースの最終コミット日から作られるため）
- push 後のデプロイは GitHub Pages が行う。完了は Actions の「pages build and deployment」の結果で確かめる

## 重要な教訓
- `@anno/shared` の fetch文字列は変更しない（publicDir契約を壊す）
- VitePressデータローダーからnamed exportは不可（`export default { load() }` のみ）
- 建物効果: FunctionalEffectsのみ集計・AttributeProviderは二重計上になるため除外
- VitePressで日本語文字の直後の `**太字**` 記法は機能しない → `<strong>` タグを使う
- VitePress SPA遷移後のアンカースクロール: `useRoute()` に `hash` は無い（`useData()` の `hash` を使う）。かつVitePress自身の遷移時スクロール処理と競合するため `setTimeout(100ms)` 程度遅延させて後勝ちにする必要がある（`nextTick` だけでは早すぎて負ける）
- `packages/shared/public/icons` にアイコンを足したら、`bun run build:site`（単体なら `bun run sync:icons`）が wiki 側 `apps/wiki/docs/public/icons/goods/` へ自動でそろえる（`scripts/sync-shared-icons.ts`。Windows ではシンボリックリンクなので何もしない）。手でコピーや `git add -f` は要らない。2026-12-10 まではこれを手で行っていて、忘れると Windows 以外のビルドでアイコンが消えていた

## 参考リンク
- anno-calculator公式: GitHub: agentquackyt/Anno117Calculator
- Bun: https://bun.sh/
