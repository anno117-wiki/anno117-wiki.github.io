# 引き継ぎ: 次回セッション向け（2026-12-22 更新・第102版）

この文書には「今の状態・次の任務・保留・注意点」だけを書く。完了した作業の記録は `docs-notes/handover-archive.md` に移してあり、開始時に読む必要はない（文中の「アーカイブX節」で必要な箇所だけ引く）。

## git状態
- **【2026-12-23・履歴の書き換え後の確認（クラウドのセッション。PC 側も確認する）】** ユーザーが GitHub のメールアドレスの誤り（`kojifujita0822@gmai.com`＝`gmai`）を `@gmail.com` に直し、**リポジトリの履歴を書き換えた**。**コミットの ID がすべて変わった**（例: 書き換え前の `958295fa`・`0af2d805` は、もう GitHub に無い）。最新は `a0cd564`（「履歴の書き換えに合わせて、文書とコメントのコミットIDを新しいものに置き換え」）。この引き継ぎ書やアーカイブの古い ID は、そのコミットで置き換え済み。タグ `v1.0` は `a265bf9d`。
  - **クラウドで確認した結果（2026-12-23）**: この環境のクローンは、環境の作り直しで、書き換え後のリポジトリから新しく取られたもの。取り直しは不要だった。①手元の `HEAD` が GitHub の `master` と一致（`a0cd564bded501e8a4da4d345281afcbc3d08280`）②履歴を全部取り寄せた（1,957コミット）うえで、全コミットの作者・コミッターのメールが `kojifujita0822@gmail.com`（3,808）と `noreply@anthropic.com`（106。クラウドの私のコミット）だけで、**`gmai.com` を含むものは0件**③書き換え前のコミットの ID は、この環境に存在しない④作業ツリーはクリーンで、push の経路も通る（dry-run）⑤`gui-ecad` も、188コミットすべて `@gmail.com`・誤りは0件。クラウドの私のコミットの作者は今までどおり `Claude <noreply@anthropic.com>`（今回直したのは PC のコミットのメール）
  - **PC 側で確認すること（未確認。クラウドからは PC の中が見えない）**: ①**PC の git の設定が直っているか**: `git config user.email` が `kojifujita0822@gmail.com`（`gmai` でない）。直っていないと、今後のコミットがまた誤ったメールになる。GitHub 側の設定（Settings → Emails）も同じアドレスか ②**PC のクローンが書き換え後のものか**: `git fetch origin` のあと `git rev-parse HEAD origin/master` が `a0cd564…` で一致するか。古い履歴のままなら、`git pull` は食い違いになる（そのまま `git pull` や `git push --force` をしない）③**取り直す・合わせるなら、先に守るもの**: `.gitignore` の対象で GitHub にも無い手元だけのファイル — `_local/`（公式ゲームデータ・研究メモ・RDA 展開。**消えると取り戻せない**）、`docs-notes/` のうち未追跡のもの（`research-*.md` など）、`node_modules/`、まだ push していないコミット・stash・ブランチ（古い ID を指している）。いちばん安全なのは、**今のフォルダを別名に退避してから、新しい場所にクローンし直し、`_local/` と未追跡の `docs-notes/*` だけを新しい方へ戻す**こと。`git reset --hard origin/master` は、未コミットの変更と古い履歴のコミットを失うので、退避してから ④他の PC・別のクローンがあれば、同じく確認する

- **（2026-12-22・第102版）アイテム一覧の効果検索・「詳細」ボタンと詳細ページ・祭りの祭神表示・神以外の祭りの開始条件を公開した: 全て push 済み・作業ツリーはクリーン**。公開の最新は `56d2554f`（Actions は success、公開サイトで PC・iPhone 13・Galaxy S8 の表示を確認済み）。更新履歴は計178件。詳細な記録はアーカイブBX節。
  - **残り（どれもユーザー未指示。着手前に確認）**: ①属性の祭りの「段階の値」の意味と開催のしくみは**未確認**（画面の数値との対応、累計か現在値か、毎回始まるか間隔・確率があるか。データに無い）。実機で確かめられたら本文の「未確認です」を直す ②祭神は、実機の祭りの画面で出る名前かどうかを確かめていない（ユピテルは付けない決定。他の祭神は公式の正式名が元） ③クエスト一覧の「封鎖: ウルカナリア祭」（`quests-list.json`）には祭神を付けていない（1か所） ④詳細ページの「取得先の内訳」の見出し（h3）は右側の目次に出ない（VitePress の目次の設定） ⑤詳細ページの文面は `japanese-humanizer` で整えた
  - **落とし穴**: 祭りの名前に神を付けるのは**表示のときだけ**（`festival-gods.ts`）。データ（`item-source-owners.json` など）の名前は変えない（「相手」の絞り込みが名前で照合するため）。新しい祭りが増えたら `festival-gods.ts` の対応表に足す。`patrons.json` は `build-patrons-dlc03.py` が `otherFestivals` ごと作る（流す前に `patrons.json` を控え、既存のキーが同一かを比べること）。一時の確認スクリプトは `_verify_tmp.ts` をリポジトリ直下に置いて実行後に消す（`@playwright/test` はリポジトリ内からしか読めない）。build:site の最中に、フックが「docs/ の必須ファイルが無い」と出すことがあるが、ビルド途中の状態を見ただけで、完了後の `docs/` には `index.html`・`wiki`・`calculator` がある（誤警告）。
- **（2026-12-21 深夜・第101版）生成データまわりのリファクタリング: 全て push 済み・作業ツリーはクリーン**。公開内容の最新は `docs/` の `d368e933`（アルビオンの劇場・兜職人の住民層）。以降の `9c7ac9ea`・`fdc72d18` と本書の更新は公開サイトに影響しない。Pages は `fdc72d18`（`d368e933` を含む）まで success を確認済み。更新履歴は175件のまま（今回の変更はユーザー判断で足していない）。経緯はアーカイブBW節。
  - **新しい道具**: `scripts/data-freshness.ts`（生成データの依存表23組。「元データを変えたら何をどの順に流すか」の正本。build:site の [0/5] が使う。単体は `bun scripts/data-freshness.ts`）／`bun run check:regenerate [ラベルの一部]`（依存表を流し直し、生成物の差分が0件かを見る。開発PCのみ・約6分。今は23組すべて差分0件）／`bun run test:py`（`tools/tests/` の単体テスト12件。`_local/` 不要）。**生成スクリプトを直したら、test:py と check:regenerate を流す**。入出力を変えたら依存表と構造表4節を一緒に直す。
  - **方針（ユーザー指示）**: A（手順の一本化）は済み。B は「生成スクリプトを触るついでに直す」で、まとめての作業はしない。対象は、assets.xml を直に読む7本（`build-buildings-data.py`・`build-chain-ratios.py`・`build-city-status-data.py`・`build-items-ja.py`・`build-patrons-data.py`・`build-splendor-data.py`・`normalize-item-quest-sources.py`）を `assets_*.py` 経由にすること。直す前後で差分0件を必ず見る。
  - **削除したもの**: 計算機の `SettingsPanel.vue`・`SettingsPanelRoot.vue`（未使用）、`tools/generate-goods-list.ts`・`generate-items-list.ts` と `bun run generate`（流すと list.json が壊れた）、`tools/build-game-data.py`（流すと techs.json を1,400行消した）。**list.json・item-compatibility.json・needs-index.json は手で保守する**。生産チェーンの足し方はスキル `add-production-chain` の手順3（書き換え済み）。
  - **Planner の残り**: 実際に読むのは `build-quests-data.py`（＋`planner_quest_steps.py`）と、突き合わせが役目の `compare-assets-vs-planner.py` だけ。クエストの移行は依頼人・地域・分類・節を開始条件から推し量る必要があり2〜4セッションの見込みで、ユーザー判断で見送り。`techs.json` の `_source` の文と変数名 `pl`・`planner` は直していない。
  - **残りのリファクタリング候補（ユーザー未指示。着手前に確認）**: (1) 上の方針Bの7本（v2.1 の assets.xml を読む5本と `build-items-ja.py` は、次のパッチで値が変わると古いまま残る恐れ）。依存表に載っていなかった生成スクリプトは 2026-12-21 に10組足した（信仰神・輝き・街の状況・スキルツリー（DLC03・繰り返し）・研究のアイコン・DLC03のスキル効果・アイギュプトの需要と生産チェーン一覧と建物アイコン・商品の生産者・アイコンの縮小版。アイテム一覧は 2.1 の土台 `build-items-ja.py` から流す）。載せる前に1組ずつ流し、直したもの: 研究のアイコンは 12-10 から DDS（`v3.0.1-steam/tech-icons`）を探せず止まっていた／輝きの競馬場ランクXの文は 11-03 に JSON だけ直していたのを `SPECIALS` に写した／patrons.json の 12-18 の手書きの配列の書き方をそろえた（中身は同じ）。載せていないのは単発のもの（クエストの流れ図・照合シート）と、信仰神の土台 `build-patrons-data.py`（v2.1）。トトの崇拝の効果の説明は、実機の表示「トトの書。図書館は範囲内の生産を20%向上させる」が正しい（ユーザー確認 2026-12-21）。`build-patrons-dlc03.py` が新祭神の建造物の名前を初回しか付けなかったのが原因で、毎回付けるように直し、サイトも直した。`.gitignore` の `production-chains-official.json` の行と手元のファイルは 2026-12-21 に消した（ユーザー指示）。
  - **落とし穴**: 古い生成スクリプトを流す前に、アーカイブで「流さない」と書かれていないか引く（今回 `build-game-data.py` を確かめずに流した）。試しに流したら、結果は `git checkout` で戻す。Windows の Python は CRLF で書くことがあり、`git status` に出ても中身は同じことがある（`git diff` で見る）。
- **（2026-12-21 夜・第99版。再起動前の区切り）全て push 済み・作業ツリーはクリーン**。公開内容の最新は `docs/` の `38efd440`（以降の `a5b63103` と本書の更新は、公開サイトに影響しない）。Pages の完了と本番ページは確かめていない。更新履歴は、効果文の書き方・ラウンジャーの亜麻畑とも、ユーザー判断で足していない（175件のまま）。経緯は下の第98版。
  - **次の候補（どれもユーザー未指示。着手前に確認）**: ①競馬場10段階の輝きの説明文を assets.xml の言い方にするか ②倉庫（-6）・水源（-26）の維持費の出どころを確かめる ③Pages の完了確認 ④Bun 1.5.1 が出たら Windows の修正を見てから試す
  - **今回決まった方針**: 効果文はサイト独自の書き方が正（assets.xml の文言表は英語の語順で分かりにくい。値の照合にだけ使う）。2.1由来479件の文は旧データのまま（値は3.0.2と全件一致）。供給は「劇場を供給: 名声 +1」
  - **AI向けの構造表**: `docs-notes/site-structure-map.md`（`CLAUDE.md` のセッション開始時の節から参照）。ファイルの追加・出力先の変更をしたら更新する
- **（2026-12-21 夜・第98版）アイテムの効果文・新しい項目の作成を assets.xml に切り替えた（push 済み）**
  - **やったこと**: `tools/apply-items-v3.py` の手順3（2.1に無い61件の作成）を、Planner の `item_catalog.json` から assets.xml に切り替えた。名前・レア度・分野・価格・対象は `assets_items.load_item_catalog()`、効果・強化後の効果は `assets_item_effects.ItemEffectText`、配分（住居・船）は `/Item[0]/Allocation`（`Ship` のとき船、無ければ住居）、取得先のライバル撃破の行は `assets_item_sources` から作る。Planner への参照（`CATALOG`・`QUESTS`・`QUEST_TEXTS`・`EN_TEXTS`・クエスト名の表）はこのスクリプトから無くなった。
  - **確かめたこと**: 切り替えの前後で、`apply-items-v3.py` → `normalize-item-quest-sources.py` を流した `items-full.json` は **HEAD と差分0件**。効果文の比較は、61件のうち Planner と違うのは3.0.2で変わった3件（185142 プラウトゥス・185136 セベクホテプ・185162）だけ。この3件は `HEROIC_FIX`・`BOOST_NOTE`（手の直し）が優先されるので出力は変わらない。
  - **`ItemEffectText` の約束**: 知らない項目が値を持っていたら `UnsupportedProperty` で止まる（新しいパッチで新しい効果が出たら、ここで気づける）。単位は `ITEM_VALUE_SPECS` の4つ目（Percental が無くても % を付ける）。倉庫の積み込み速度は、アイテムでは「品物の移送速度」（`ITEM_TABLE_KEY`）。
  - **2.1由来479件の効果文の照合（同日・第98版の続き）**: `ItemEffectText` に未対応だった約25種類の項目（燃料・労働力の置き換え・バリスタ系・風・移送速度・倉庫の保管量・入力の置き換え・競馬場・都市施設・交易収益など）と、ヒロイックの `mythic_lines()`（「必要名声」と `/Item[0]/MythicEffect` の行）を足した。`items-full.json` の効果・強化後の効果958行を、数値だけ（符号は無視）で突き合わせた結果、**958行すべて 3.0.2 の assets.xml と一致**（値の更新は不要）。文の書式は153行ほど違う（旧データは「追加の品物: 布 1/10」「サンダル: 名声 +3」「追加生産力：○○」と「肥沃度」の2行など。assets.xml の文言表は「1tの布を10サイクル毎に追加で生産」「名声を供給されたサンダルから提供する」など）。assets.xml の文言表は英語の語順のままで分かりにくいので、サイトの独自表現を正とする（ユーザー判断 2026-12-21）。**479件の文は旧データのまま**。assets.xml は値の照合だけに使う。新しい61件の効果文も、供給・追加の品物は上の書き方にそろえた。`mythic_lines()` は `apply-items-v3.py` に未接続（新しい61件のヒロイックは `HEROIC_FIX` の手の直し）。次のパッチでは、`items-full.json` と `ItemEffectText` を数値で突き合わせれば、変わった値を見つけられる（照合スクリプトは `%TEMP%` にあって消えるので、必要なら `tools/` に作り直す）。
  - **効果文の書き方をそろえた（ユーザー指示 2026-12-21、push 済み）**: 供給の効果は、新旧とも「劇場を供給: 名声 +1」（半角コロン。128行）。新しい項目の追加の品物は、旧データの「追加の品物: 銀 1/6」の書き方（毎サイクルは 1/1）。変換は `apply-items-v3.py` の `to_site_wording()`（冪等）。表示は `items-format.ts` の `mergeSupplyEffects`（同じ供給元は「劇場を供給: 収入 +2／名声 +0.5」に1つにまとめる）。`build:site` と `check:mobile`（iPhone 13・Galaxy S8）は OK。**更新履歴 `updates.json` には足していない**（ユーザーに確かめる）。追加生産力（新3行）は、表示側の整形が両方の形に対応しているのでデータは変えていない。
  - **比率の亜麻畑と鮮度チェック（2026-12-21）**: ラウンジャーの比率（`chain-ratios.json`）に亜麻畑の数が無かった。原因は、2026-11-19 の 3.0.1 合わせの修正でチェーン `loungers.json` に亜麻が加わったのに、比率を作り直していなかったこと（コードや assets.xml の問題ではない）。`build-chain-ratios.py` を再実行して直した（push 済み `38efd440`）。再発防止として `build-site.ts` の鮮度チェック（[0/5]）に「`productions/*.json` が `chain-ratios.json` より新しければ警告」を足した。**チェーンの JSON を直したら `python tools/build-chain-ratios.py` も流す**。v3.0.2 と v2.1 の5つの照合（建物効果・信仰神・輝き・街の状況・比率）で、ほかに残るのは: 競馬場10段階の輝きの説明文（現行は「馬ブリーダーの周囲（競馬場の周囲ではない）」、assets.xml は「円形の範囲内」。数値は同じ20%）と、倉庫（-6）・水源（-26）の維持費の出どころ（v2.1・v3.0.2 の assets.xml に金額の記載が無く、3.0.1 の更新 `9de08f40` で入った値）。値の食い違いは無かった。
  - **残り**: ①183259（ラムセス）の強化後は、`ChangeNeedAttributesOf` が無く Planner も空なので効果文を出していない（assets.xml には幸福度 +2・信仰 +3 がある。画面での見え方は実機で未確認）。②2.1からある479件の効果文は、`items-full.json` のまま（assets.xml との全件照合はしていない。したければ `ItemEffectText` と突き合わせる）。③名前表（`name()`）は切り替え済み。④`docs-notes/handover` の「assets.xml への置き換えは打ち止め」の項は、アイテムの効果文についてはこの版で解除された（ユーザー判断）。
  - **Bun 1.5 の追加調査（2026-12-21）**: 最新は 1.5.0（2026-12-18）で、1.5.1 は未リリース。**結論は様子見のまま**（1.5.1 が出たら変更履歴で Windows の修正を見てから試す）。公式記事（https://bun.com/blog/bun-v1.5）は一部が要約のみで原文未確認。
    - 良くなる点（公式の計測・Windows Server 2025）: libuv 廃止で大きなファイルの読み込み約4.5倍・小さなファイル約2.5倍・`spawnSync` 約2倍、温かいキャッシュの `bun install` は最大約3.8倍。遅くなる点: 連続 IPC 約5.5倍、1件ずつの `fs.read()` と localhost fetch が15〜17%。
    - このプロジェクトへの影響: Bun 固有 API は `scripts/check-mobile.ts` の `Bun.serve()` だけ（404 は自前で返し、`Bun.file()` は使っていないので 403/404 の変更は無関係）。`check`・`lint`・`fmt`・`compile` という名前の script は無く、script 名の食い違いも無い。`build-site.ts` は `execSync` で wiki のビルドを子プロセスとして起こす（libuv 廃止の影響を受けうる）。Windows の `.cmd` 引数の制限は `bunx playwright install chromium` に無関係。
    - 未確認: vitepress・vite・playwright がこの PC で問題なく動くか、`bun.lock` への影響（記載なし。`git diff bun.lock` で確かめる）、Windows の最小要件。
    - 更新するなら: `C:\Users\kojif\.bun\bin\bun.exe` を退避 → `bun install` と `git diff bun.lock` → `build:site` の所要時間を1.4.4と比べる → `check:mobile`（iPhone 13・Galaxy S8）→ 問題があれば exe を戻す。
  - **その他の状態**: 取得先・クエスト・栄誉の殿堂・更新履歴・効果文の書き方は全て push 済み。bun は 1.4.4 のまま（1.5.1 以降まで様子見）。
- **（2026-12-21・第96版）アイテムの取得先を assets.xml から作る方式にした（クエスト・栄誉の殿堂も）: 取得先の確率つき分までは push 済み（`bee7db72`）。クエスト・栄誉の殿堂の分はコミット済み・未 push。更新履歴は1件足した（計175件）**
  - **きっかけ**: 「小宇宙学者-マクロビウス・ミヌキアヌス」(80221) の取得先にヘロン地方長官が無かった。原因は `apply-items-v3.py` が、2.1に無い新しい項目の取得先しか作り直さず、2.1由来の項目は2.1のデータ（Item Inspector）の古い文面のままだったこと（DLC03で加わったヘロン・カンディス・新しい祭り4種が抜けていた）。
  - **新モジュール `tools/assets_item_sources.py`**: v3.0.2-steam の assets.xml の抽選プールから、取引・契約・撃破ドロップ・祭り・来訪者・スキルの報酬・ライバル撃破の取得先と確率を計算する（`assets_items.py` と同じ作り）。商人の `/Trader/OfferedItems`・`/ContractProvider/ItemRewards/Item[n]/ItemRewardPool`（n=0,1,2 が並・良・最高）・`/Participant/ShipDropRewardPool`、祭りの `/Festival/ItemRewardPool`、来訪者の `/VisitorsConfig/VisitorPools`、研究の `/Tech/Rewards/Items/Item[n]/ItemAsset`。重み0の枠は入手先にしない。
  - **Planner の契約・撃破ドロップの確率は間違い**: 契約の報酬プールにある「何も出ない枠」（重みだけあってアイテムが無い）を数えておらず、契約(並)は約10倍、(良)は約3.3倍、(最高)は2倍の値。assets.xml の計算は、2.1由来の旧データ（取引・契約・撃破ドロップ235行・祭り75行）と全件一致。取引・祭り・来訪者・スキルは Planner と一致。DLC03の33件に入っていた Planner の誤った契約・撃破の確率も直った。
  - **`apply-items-v3.py` の手順3b**: 全項目の確率つき取得先を assets.xml から作り直す。表示する行（表示する相手・祭り・来訪者・スキル）が11件以上ならまとめ表示（`POOL_THRESHOLD`）。クエスト・栄誉の殿堂・ライバル撃破の行はそのまま残す。表示する相手は `SHOWN_OWNER`（ユリア・アウグスタとライバルは出さない。ウァレリアは2人いるので確率の高い方）。`build-item-source-kinds.py` も同じ元データ（クエスト・栄誉の殿堂だけ Planner）。結果として 44118・54023 はまとめ表示になった。2.1由来の項目で消えた行・値が変わった行は無い（増えたのはヘロン・カンディス・DLC03の祭り4種）。
  - **クエストの取得先も assets.xml から作る**（新 `tools/assets_quest_sources.py`）: クエスト（StoryLine）の `/StoryLine/StartConnector` から部品の参照をたどり（流れではない参照の値 `ConditionPlayerCounter/Context`・`ConditionDoesQuestComponentExist/ComponentGUID`・`ConditionTimer/TimeLimit`・`EmbeddedInfotip` はたどらない。これで449件中448件が Planner の部品の集合と同じ。残り1件は Campaign Act 2 で Planner の方が1つ多い）、報酬の行動（`ActionAddGoodsToItemContainer`・`ActionAddItemToMetaStorage`・`/Reward/RewardAssets`・`ActionReplaceItem` の NewItem・`ActionBindItemToQuest`）を探す。クエスト一覧（`quests-list.json`）にあるクエストだけ出すと、**サイトの今のクエスト行と全アイテムで一致**。一覧に無いクエスト（例: 150118 噴火の総督の判断）は出さない。`apply-items-v3.py` の3bがクエスト行を作る（古い手作業の表 `EXTRA_QUEST_SOURCES`・`REPLACE_QUEST_SOURCES` は `normalize-item-quest-sources.py` から消した。名前の統合 `ALIASES` は残す）。ユーザー判断で直した5件（71438・71441「チュートリアル: 生産力」、94567「外交: 先人たちのルーツ」、44112「行方不明の商品」、159507「ディアナのコレクション」）は assets.xml の結果と同じ。画面の見出しとの食い違い・ディアナのコレクションの報酬が確実かは実機で未確認。判断の選択肢の片方だけで手に入る報酬もクエストの報酬に含まれる。79958 は Planner だけが「外交: 先人たちのルーツ」とするが、assets.xml には報酬の行動が無い（サイトも無し）。
  - **栄誉の殿堂も assets.xml から作る**: assets.xml にはカード（`HallOfFameItem`）はあるが、アイテムとの結びつきが無い（サーバー側とみられる）。そこで「どの入手元（取引・契約・撃破・祭り・来訪者・研究・クエスト・ライバル）にも無いアイテム」を栄誉の殿堂にした（消去法）。3.0.2で Planner と同じ11件。件数が `HALL_OF_FAME_COUNT`（11）から変わると `apply-items-v3.py` が警告する。新しいパッチでは、警告が出たら消去法がずれていないかを確かめる。
  - **未着手**: `apply-items-v3.py` はまだ Planner のカタログ（効果文・新しい項目の作成）を読む。
  - **bun**: このPCは 1.4.4。1.5 は 2026-12-18 に出たが、ユーザー判断で 1.5.1 以降まで様子見（調査: `bun.lock` や scripts への影響は見当たらないが、Windows の libuv 廃止で IPC・fs が15〜17%以上遅くなる。移行ガイドは未確認）。更新するなら先に `C:\Users\kojif\.bun\bin\bun.exe` をコピーして退避し、`bun install`・`git diff bun.lock`・`build:site`・`check:mobile` で確かめる。
  - **落とし穴**: 取得先を直すときは `python -I tools/apply-items-v3.py` → `normalize-item-quest-sources.py` → `build-item-source-kinds.py` → `bun run build:site` の順。`apply-items-v3.py` は再実行しても差分が出ない（冪等）ことを確かめてある。
- **（2026-12-20 夜・第95版）取引アイテムの2ページ・パッケージ更新・計算機のリセットボタンを公開した: 全て push 済み（公開の最新 `cb3b2509`。以降は引き継ぎ書のみの更新）・作業ツリーはクリーン・デプロイ success**。経緯はアーカイブBV節。
  - **新ページ**: `/wiki/trader-stock`「交易商別取引アイテム」（取引できる401件を交易商10人ごとに。確率・価格・他の取引相手・並べ替え）と、`/wiki/trader-items`「特定の取引相手から購入できるアイテム」（1人の交易商だけのアイテム82件。切替・並べ替え・確率）。左メニューと上部メニューにも載せた。
  - **確率は assets.xml（3.0.2）から再現できる**（報酬プールの重み。Planner の2,094組と完全一致）。取引の相手も3.0.2と一致。確率は実機では未確認（ページに「未確認」の注記つき）。
  - **更新履歴は計174件**: アイテム関連4件を1件に集約し、計算機のリセットを1件追記。取引2ページの並べ替えなどの手直しは、ユーザー指示で足していない。
  - **パッケージを小さく更新**（vite 8.4.4・vue 3.5.48・playwright 1.66.1 など）。見送り: TypeScript 7・vue-tsc 3・@types/node 26。Playwright の更新後は `bunx playwright install chromium` が要る。
  - **計算機のリセットボタン**: 右パネル「補正の設定」の上部。確認なしで全設定（専門家アイテムのチェック含む）を初期値に戻し、プリセットは残す。`SettingsPanel.vue`（保存設定パネル）は画面から開けないデッドコード。
  - **落とし穴**: 計算機を静的配信して Playwright で確かめるときは、外部リクエストを `abort` する（しないと初期化が終わらない）。Python は `python -X utf8 -I`（環境変数 `PYTHONUTF8` は `-I` で無効）。交易商の資産は `<OfferedItems>` から前の `<Asset>` へ戻って探す（海賊3人が取れる）。
  - **次の候補**: 第94版の候補（序盤攻略の節の追加など）がそのまま有効。ほかに、`techs-dlc01.md` 18行の未修正の食い違い（A38）、計算機のリセットに確認を足すか（今は無し）。
- **（2026-12-20・第94版）未確認項目の再検証・検索分析・アイテム一覧の入手先の絞り込みを公開した: 全て push 済み（公開の最新 `35dd83ad`。以降は引き継ぎ書のみの更新）・作業ツリーはクリーン**。Pages の完了確認は未確認。経緯はアーカイブBU節。
  - **新しい生成スクリプト `tools/build-item-source-kinds.py`**: アイテムの元データ（Planner のカタログ `_local/anno-official-data/v3.0.1-planner/item_catalog.json`）から `item-source-kinds.json`（入手先の区分）と `item-source-owners.json`（相手の名前）を作る。**アイテムの元データを更新したとき（`apply-items-v3.py` などを流したあと）は、このスクリプトも流す**。Windows の開発PCのみ。表示用の取得先の文が畳まれた項目（11件以上）は、文から区分を作れない。
  - **アイテム一覧の絞り込み**: 「入手先」（8区分）と「相手」（交易商など11人・祭り16種。ウァレリアはラティウムとアイギュプトに分けた。取得先の欄の文は、両方を「ウァレリア」と書いたまま）。`items.md`・`items.data.ts`。元データの `items-full.json` は変えていない。
  - **未修正の食い違い**: `techs-dlc01.md` 18行「研究してもアイギュプトの住民の需要にはなりません」は、3.0.2のデータ（研究「ルダス」の解放内容に需要 151737 が入る）・パッチ3.0.1の記述と食い違う。実機で確かめてから直す（未確認一覧 A38）。
  - **次の候補（ユーザーと検討した順）**: 序盤攻略に「プレブスへの昇格」と「最初の交易」の節を足す／キャンペーンとサンドボックスの違いの節（検索語「フリーモード」。ゲーム内の説明文は「クリア後はサンドボックス形式」。「お名前クエスト」は何を指すか不明）／アイテム一覧の取得先欄で、畳まれた項目の相手を出す（今は絞り込みでしか分からない）／2〜3週間後に Search Console の書き出しをもらい、3ページの title・description 変更の効果を測る（変更前: 戦略ガイドCTR 10.3%・アイテム一覧9.3%・交易ガイド6.3%）。
  - **A4 の手がかり**: 来訪者の設定の `PitySystemPercentage`=180（救済の仕組み。意味はデータに無く、本文・調査メモには未記載）が、画面の確率と式のずれの原因候補。実機で確かめる前に本文へ載せない。
  - **落とし穴**: `check:mobile` の `--page` は、Git Bash で `/wiki/items` と書くとパスに変換される。`export MSYS_NO_PATHCONV=1` を付けるか、先頭の `/` を付けずに `wiki/items` と書く。
- **（2026-12-18 夜・第93版）DLC03ガイド・信仰神・アイテム一覧の手直しを公開した: 全て push 済み（公開の最新 `6ee6d7ed`）・作業ツリーはクリーン**。push 時点で Pages は building。完了と本番ページは確かめていない。更新履歴は、ユーザー判断で全て足していない（計172件のまま）。
  - **引き継ぎ書の整理**: 第75〜90版の古い記録をアーカイブBT節へ移した（原文のまま）。今も効く決まりは「前版までの持ち越し」の先頭の1行に残した。
  - **建物効果のアイコン**: アルビオンの劇場（運動場の絵だった）・貯水池（水源と同じ絵）・兜職人（ビーバー帽子職人と同じ絵）を、建物データのアイコンに直した。**判断保留**: アルビオンの市場は、建物効果がケルト風（`public_celtic_marketplace`）、建物データがローマ風（ラティウムと1行に統合）で食い違う。ケルト風のほうが合いそうなので触っていない。兜職人の絵（かつらの土台）は実機未確認。
  - **信仰神の崇拝の効果に対象を追加**: セベク（鳩小屋の建設先: オリーブ農家・ザクロ農場・ブドウ園・ラベンダー農家・青スイレン農園の5件。ナツメヤシ農場は効果のプールにあるが建設先に無いので除いた＝ユーザー判断）、エポナ（サイロ。地域別: ラティウム・アルビオンは羊牧場・養豚場・馬ブリーダー、アイギュプトはラクダ牧場・羊牧場・サンガ牛牧場・馬ブリーダー）。データは `patrons.json` の `wonder.targets` / `wonder.targetGroups`、生成は `tools/build-patrons-dlc03.py`、表示は `PatronDetail.vue`。
  - **DLC03ガイドの穀物庫**: 生産性 +15/+25/+35%・人口ボーナス +1/+2/+3・保管量 100/200/300t の表にした（`stack-table`）。生産性と人口ボーナスは実機未確認（本文に「（未確認）」）。
  - **あふれとネズミ**: 節の冒頭に「穀物庫の保管量は素にもあふれにも使わない」を明記。「平均倍率の出し方」と計算例1〜3（広大8基・害獣駆除40回・素6,000t・Easy。貯蔵所2/1/0基で、リスク約15%/約11%/約1.2%）を足した。比較表の害獣駆除も40回にそろえた（実機の計算例は38回のまま）。式の出どころは `docs-notes/research-granary-overflow.md`。キャットゥルス・ミウトの低減は、実機で穀物庫に効かなかった（2026-11-15）ので計算例に入れていない。
  - **灌漑**: 水路の両側 8 タイル、アイギュプトの貯水池（シスターン）は半径 15 タイルの円形（assets.xml の `IrrigationConfig - Egypt`。実機未確認の注記つき）。「運河」を「水路」に、「ノーリア水車」を「ノリア（水車）」に直した。patch-notes の「運河の端の部品のずれ」は公式修正項目の記録なのでそのまま。
  - **アイテム一覧の表示**: 同じ供給元の効果を1つにまとめる（例: 劇場の供給を受けると、収入 +2／名声 +0.5。`items.md` の `mergeSupplyEffects`。クレオパトラ・ハヌス・儀式の画家など22件）。元データは変えていない。
  - **層重ねの鎧職人（A41）**: ユーザーが実機でラティウムの木こりへの効果を確認したので、札「3.0.2で変わった値です（未確認）」を外した（`apply-items-v3.py` の `CHANGED_302` は空）。未確認一覧は A分類 18件。
  - **解決済み**: 「暴動鎮圧」はクエスト一覧には出ていなかった。
  - **落とし穴**: `build:site` のあとの `docs/` コミットを出力を捨てて流したら、一度コミットが入らなかった（`git log` で確かめて気づいた）。コミットは結果を見る。`docs-notes/` は `.gitignore` 対象と書いてあるが、実際は Git 追跡下（`git diff` に出る）。
  - **次の候補**: Pages の完了確認／アルビオンの市場のアイコン／ガイドの穀物庫・灌漑の数値の実機確認／あふれの1・2段階目と Medium・Hard の確率の実機確認／引き継ぎ書の第91版以前（下）の整理を続ける
- **（2026-12-18 夕方・第92版）クエスト一覧の大きな改善を公開した: 全て push 済み（公開の最新 `b4627f26`）・作業ツリーはクリーン**。デプロイ（Pages）の完了と本番ページは、確かめていない。完了の記録はアーカイブBS節。
  - **件数は288件**（「執務日」を事件ごとの10項目に分けた。`quests.md` と `wiki/index.md` の手書きの件数も288に直した）。第91版の「279件」は古い。
  - **元データを annohead 3.0.2版（commit `865dcdc6`）に切り替えた**（`_local/anno-official-data/v3.0.2-annohead/`。旧 `v3.0-annohead/` は残す）。クエストの差は「パンドラのアンフォラ」の分かれ道が1つ増えただけ（結果は同じ）。流れ図のスクリプト2本は手書きの SVG で DB を読まないので、作り直しは不要と確認済み。
  - **更新履歴**: ユーザー判断で、この回の変更の分は足していない（足したのは「執務日とヘロン承認」「外交の変化」の2件。計172件）。「実機では未確認です」を「（未確認）」にそろえたとき、過去9件の文も書き換えた。
  - **未確認の表記は「（未確認）」にそろえた**（ユーザー指示 2026-12-18）。新しく注記を足すときも同じ形にする（生成スクリプトの `*_NOTE` 定数、`apply-items-v3.py` の `CAUTION_301/302` も同様）。未確認メモ `unverified-items.md` に A42（執務日のヘロン承認・外交の傾向）を足した。
  - **実機で確かめていないもの**: ヘロン承認の +1 になる17個の選択肢と報酬の段階（20,000・40,000・60,000）、「ライバルとの遭遇」「敵との遭遇」の外交の傾向（好意的・無礼。8人と3人で同じ値）、ディアナのコレクションの金額（10,000〜100,000、進行度で変わる）と品物の抽選。デキムスの2番目の選択（マルシア・マルクス）は、男性主人公の「要求に従う」が文面と値で食い違う（データの誤りかもしれない。読み取ったまま載せた）。
  - **【解決済み 2026-12-18】** 「暴動鎮圧」の指摘は、ユーザーが確認し、クエスト一覧には出ていなかった。対応不要。
  - **やったこと（表示）**: 依頼人「皇帝」を追加（男皇帝カリドゥスと女皇帝ユリアを統合。38件）。「自動読み取り」のバッジを非表示にした（データの `auto` は残してある）。仮訳の部分を赤字にした（クエストごとの `prov`。表示は `QuestList.vue` の `hl()`）。「執務日」は続き物（1/2・2/2）で並ぶ。
  - **落とし穴**: `apps/wiki/docs/wiki/quests-list.json` は生成物だがソース側（`apps/`）にある。**`build:site` の前にソースとしてコミットする**（今回、先にビルドして `docs/` だけコミットしかけた）。`build:site` の後のフックの「docs/ に主要ファイルが無い」は、また誤報だった（`ls` で全てあった）。
  - **やっていないこと**: パンドラのアンフォラの新しい分かれ道（HideInAlbion）の意味の調査、annohead が3.0.2で変えたアイテム側の差分の確認（クエスト側は見た）、「敵との遭遇」「ライバルとの遭遇」以外の外交の理由の洗い出し。
- **（2026-12-18・第91版）クエスト一覧とアイテム一覧の改善を公開した: push 済み（公開の最新 `af5c22f9`）・作業ツリーはクリーン**。デプロイ（Pages）の完了と本番ページは、確かめていない。経緯はアーカイブBR節。
  - **一覧の現状**: クエスト一覧は **279件**（自動読み取り51件）。効果の札353枚すべてに効果の中身が付く。件数は `quests.md` と `wiki/index.md` に手書きなので、一覧を増減したら両方を直す。
  - **更新履歴は意図して足していない**: 2026-12-18 の5件（計170件）より後の変更（条件の「以上」・内部変数の日本語化・36件と住居のアップグレードの除外・×N・縄の説明）は、ユーザーが「足さずに push」を選んだ。聞かれたら、足すかをユーザーに確かめる。
  - **実機で確かめていないもの**: 効果の中身の数値と言い回し（「島全体」「地域全体」「野営地の近くの生産施設」、%の付かない移動速度・攻撃速度・士気などの単位）。「ピラミッドの修復への貢献度」は、ゲームの文言表に語が無く、説明文から取った言い方。一覧の見方に「実機では未確認」と書いてある。
  - **【解決済み 2026-12-18】** 「暴動鎮圧」の指摘は、ユーザーが確認し、クエスト一覧には出ていなかった。対応不要。
  - **やっていないこと**: 船データの一覧（`ShipsTable`）のスクロール問題の確認、計算機 E2E の再実行（`playwright.config.ts` の `webServer` を2つに変えた後）、サブエージェントが直したサイト文面の1文ずつの読み直し（差分の機械検査のみ）。
  - **クエスト一覧の生成（`tools/build-quests-data.py`）の約束**: 比べ方の既定値は「以上」。出したくない効果は `HIDDEN_EFFECTS`、出したくないクエストは `EXCLUDED`（ユーザー判断で理由を書く）。効果の文は `tools/assets_quest_effects.py`（assets.xml 3.0.2）。新しい項目を足すときは `PERCENT_SPECS`・`VALUE_SPECS`。内部変数の訳は `tools/quest_conditions.py` の `BOOL_VARS`・`NUM_VARS`（ゲームの変数の説明文は assets.xml の `Comment`）。生成物は毎回、旧データと辞書で比べて、意図した差だけか確かめる。
  - Windows で Planner の JSON を Python で読んで日本語を出すときは `PYTHONUTF8=1` を付ける（付けないと `cp932` で止まる）。
  - `build:site` の後に、フックが「docs/ に主要ファイルが無い」と出すことがあった。実物を `ls` で見ると全てあり、誤報だった。`[5/5]` の OK と `ls` を信用する。
- GitHub Pagesデプロイの確認は `gh run list --repo anno117-wiki/anno117-wiki.github.io --limit 5`
- **`docs-notes/` は `.gitignore` 対象**（`handover-next-session.md` / `handover-archive.md` / `building-icon-mapping.md` / `how-to-edit-site.md` / `dlc03-ingame-checklist.md` / `unverified-items.md` / `research-ps5-controls.md`（2026-11-03追加） / `rda-extraction-plan.md`（2026-11-04追加） / `wiki/` のみ例外で追跡）。次の調査メモ3本は**ローカルのみでGit未管理**
  - `docs-notes/research-alt-producers-coal-gold.md`（石炭・金の生産元、信仰神、サイロ、実機確認の記録）
  - `docs-notes/research-splendor-hippodrome-colosseum.md`（競馬場・円形闘技場の輝きバフ。2026-10-17夜に実機確認を大量に追記: 競馬場の報酬内訳、円形闘技場の試合、建設フェーズI〜IV、効果X）
  - `docs-notes/research-hippodrome-racer-stats.md`（2026-09-22新規。競馬場レーサー適性`ItemRacerPreset`の全数値、Item Inspectorリポジトリの配布方式変更リスク。2026-10-17にコモン御者の試走12回の記録を追記: 初期値1〜3・上限差+3〜+7でCommonプリセットと整合、上限到達後は変化なし。2026-11-26に設定「戦車御者のステータスをシャッフル」と実機の上限値4人分を追記）
  - 消したくない場合は `.gitignore` に例外を足すか、必要な内容を別ファイルへ移すこと


## 次のパッチ
- 3.0.2 までは反映済み。次の版の告知は未確認。出たら、版ごとの新しいフォルダ（例 `v3.0.3-steam/`）に assets を取り直し（古い版は消さない）、前の版との差分を取って、変わった値だけ生成スクリプトを流し直す（流したら差分を見る）。対象は専門家の効果と対象・計算機の `data/items`・船の編成（`ShipConfiguration`）・研究の条件文・特性名。配信の版と時刻は Steam のお知らせで確かめ、PS5 のクラッシュの様子もユーザーに聞く

## 未コミット作業
なし（2026-12-20・第94版の時点）。`docs-notes/research-*.md` はGit管理外

## 建物データ（`tools/build-building-specs.py`）の注意点（2026-12-02。経緯はアーカイブBJ節）
- 読み元は assets.xml と `.ifo`（Planner は読まない。部品は `tools/assets_building_ranges.py`・`tools/assets_building_sizes.py`）。次のパッチで版を取り直すときは `.ifo` の展開も要る
- 範囲の欄は、置いたあと円が出る建物だけ（建物自身の効果・スキルで足される効果・攻撃範囲・建設の制限範囲）。専門家・祭りで付く分は数えない。採集する建物は「森 半径8タイル・必要量80」
- 載せない建物は `NOT_LISTED_GUIDS` など。エジプトの金鉱152249は、実機で建てられるか**未確認**なので載せていない
- 更新履歴には、氾濫原の農場6件の追加を書いていない（ユーザー判断）


## 前版までの持ち越し（要点。詳細はアーカイブBG節）
- **（2026-12-18 アーカイブBT節へ移した記録の要点）** 目次の無いページを作ったら frontmatter に `pageClass: no-outline`／h2 の直前には `---` を書かない／E2E は `workers: 2`（4並列以上は PC の通信が止まるので試さない）、VPN 接続中は DNS の遅れで Playwright が遅い／`build-ships-data.py` は実機の値（`MEASURED_SEA`・`MEASURED`）と食い違うと止まる。新しい実機の値はそこに足す／建物効果ページの並びは建物データの並びを借りる／`tools/build-calculator-items.py` 以外の古い版の経緯はアーカイブBT節
- **作り直しの手順（クエスト一覧など）**: `python tools/build-quests-data.py` → `python tools/normalize-item-quest-sources.py` → `bun run build:site`
- **`tools/build-calculator-items.py` は `ja.json`・`en.json` の `specialists` も書く**。流したら必ず差分を見てコミットする（戻すと計算機にGUIDがそのまま出る）。差を見るなら `git diff --ignore-cr-at-eol`。アイテムを増やしたら、互換表の全アイテムが `specialists` に日英とも入っているか確かめる
- **計算機のアイコンの色**: 費用・維持費のアイコンは真っ黒をダークで、真っ白をライトで `invert(1)`（`Utils.ts` の `costIconToneClass`）。アイコンを足したら明るさを確認して、どちらかの集合に入れる。リージョンボタンのアイコンは `mask-image` 方式（画像の色のままには戻さない）
- **`I18nManager.ts` の翻訳取得は `cache: 'no-cache'`**（GitHub Pages の10分キャッシュで古い `ja.json` が残るため）
- **Git Bash で `check:mobile -- --page /wiki/...` を使うときは `MSYS_NO_PATHCONV=1` を付ける**
- **クエストの流れ図（SVG）は手で直さず、生成スクリプトを直して流す**（文字寄せは `text-anchor` 属性。`custom.css` の `.qsvg text`）
- **assets.xml への置き換えは打ち止め（ユーザー決定 2026-11-21）**: 研究の未対応40件・アイテムの効果文・建物の占有マスは、Planner が更新を止めたら再開を検討する
- **次の候補**: 船の戦闘値の実機照合／ダメージの式の調査／研究の生産性補正（アイギュプトの農場+10%など9件）を計算機に足すか／穀物庫の大型・広大の実機確認／クエスト一覧のうち読めない1件の条件／公開後の見た目の確認で出た直し

## 次セッションのミッション
以前ここにあった長い記録（11/5〜11/6のアイギュプト対応の経緯、コメント機能の実装経緯、パッチ3.0ノートの対応表、10月の確認記録など）は、整理してアーカイブAT節へ全文を移した。今も効く仕様・手順と、未決の項目だけをここに残す。

**具体的な次の作業の候補**（急ぎは無い。着手前にユーザーへ確認）:
- 整合性の残りは無し（E6・アルダーの表とも第62版で対応済み）
- ギムナシアリコスの昇格条件を実機で確認（アーカイブBG節の「2026-11-13 午前の作業」）。照合シート節8の残りも、気になるものから
- 未確認の残り（C10など）を、画面が手に入った順に確かめる（アーカイブBG節の「2026-11-13 午後の作業」）
- 未決・保留は下の「保留・未解決」の節。決める前にユーザーへ確認する

### 仕様と手順（今も有効）
**建物効果ページの仕様（2026-11-05午後に更新、詳細はアーカイブAM節）**: 需要Tierは「その建物を必要とする最初の住民層」で、住民が直接必要としない建物は「層なし」（`tools/apply-demand-tier.py` とアイギュプトは `build-buildings-aegyptus.py`）。効果の補正値も関連アイテムもスキル追加効果も無い建物は載せない。**`build-buildings-data.py` を実行すると tier は現行JSONから維持されるが、効果値の再生成後は `apply-demand-tier.py` も実行すること**。以下は午前の記述: アイギュプトの建物のうち既存と効果値が同じ64件は既存の行に統合し、需要Tierを併記する（別行は値が違う3件とアイギュプト専用のみ）。アイギュプトの建物のアイコンは `build-buildings-aegyptus.py` のあとに `tools/build-aegyptus-building-icons.py` を実行して用意する。DLC03のスキルの追加効果3件は `tools/build-skill-bonuses-dlc03.py` で生成し、画面に未確認と出す。**保留**: 社会ツリー「ヴィラの訪問」（総督のヴィラの名声+200）はサイトに無いが、載せるのは保留（ユーザー決定）

**計算機のアイギュプト版で知っておくこと**: 共通商品51点のアイギュプト版チェーンは未実装（範囲Aのため）。アイギュプト選択時に、いわし・ウナギ・ザル貝・馬など既存の「起点商品」も一覧に出る（起点商品は全地域に出す既存の仕様）。氾濫原の農場は普通の畑（`arable_farm`）として扱うので「農業水路」の効果が掛かる。`tools/generate-goods-list.ts` は list.json を作り直す古いスクリプトで、実行するとアイギュプト分が消える（実行しない）。wiki側の `goods` `production-chains` `regions` のデータローダーは list.json の `aegyptus_*` を除いてある（wikiは専用データから足すため。外すと二重表示になる）

**3.0配信後の実機確認が必要なもの（2026-11-05 午後に、実機の値を書き込む照合シート `docs-notes/dlc03-verify-sheet.md` を作成。サイトの値を並べてあり、実機は食い違いだけ書く。`tools/build-dlc03-verify-sheet.py` で作り直せる（実機列の記入は消えるので、作り直す前に写す）。旧 `dlc03-ingame-checklist.md` の1〜10節の空欄の表は、もう埋めない）**: 今日の追加分はすべて「ゲーム内データ（3.0）。実機との照合は未確認」。ページに未確認と書いた箇所（新祭神の局所効果2・スキルツリーのつながり・一部の条件表記）から順に、実機で確かめて直す。食い違えば実機を優先

- **【2026-11-05・最重要】`assets.xml` の代わりに使える3.0の全データを発見: `Taludas/Anno-117-Planner`（v1.0.0、MIT、gameVersion 3.0.1733841、Asset Extractor で抽出・変換した JSON。建物723・生産施設233・街の状況・住民・需要・効果・研究・信仰・交易・祭りなど、全12言語）**。主要分を `_local/anno-official-data/v3.0-planner/` に保存済み（確認結果は同フォルダの `FINDINGS.md`）。`Anno-117-Layout-Tool`（v3.0.0.0）にも `building-data.json` 等あり（未取得）。作者の変換データで公式の生データではない。**ゲームデータとアイコンは© Ubisoft、アイコンは使わない**。日本語は単語間にゼロ幅スペース(U+200B)が入るので除去してから使う
  - アイテム(`tools/apply-items-v3.py` → `items-full.json`): 水道スペシャリスト2件を3.0値に(アクイラ+100%、ドゥクトゥアリウス+25%。強化後は+250%のまま)、90573と「厄介な監査」(157067、クエストの負の効果)を除き、DLC03の61件を追加(480→540)。**`build-items-ja.py` は2.1用なので、実行したら必ず `apply-items-v3.py` も実行する**。強化条件は名声などの数値条件だけ文章化し、他は「未確認です」(20件)、取得先で書式が決められないものも「未確認です」。ほか既存480件の数値はカタログと突き合わせ済みで、差は水道2件のみ

### 未決・進行中
- **【2026-11-04】PS5版の操作方法ページを掲載済み（push済み `6be588fe`まで、`/guide/controls`。経緯はアーカイブAJ節）**: 載せたのは実機確認・ユーザー申告の分だけ。**残課題（ユーザーがスクショ等を渡したら調査メモ `docs-notes/research-ps5-controls.md` を更新してからページに反映）**: 複製・移転で建物を選ぶボタン、装飾ツールで建物を選ぶ方法と赤青の丸の意味、「R2長押しでメニューを切り替え」の切り替え先、操作ガイドの他のタブ、お気に入り編集の決定ボタン、一人称モード中の星印（方角パネルに出る）の意味。PC版・Xbox版は「情報を募集しています」のまま。ボタン記号はSVG（`.pad-*` クラス）なので、新しい表を足すときも同じ書き方にする。

### コメント機能（Worker）の運用と残件
- **コメントの運用（2026-11-01変更、Version `5c7d97cf`）**: サイトは open・closed どちらのIssueも表示する。**ラベル `hidden`（作成済み）を付けたIssueだけ、サイトから隠れる**（返信も受け付けない）。運用は、新着=open=未対応の受信箱（`gh issue list --repo anno117-wiki/anno117-wiki.github.io --label user-comment --state open`）→返信などをしたらclose（サイトには残る）→荒らし・不要な投稿は `gh issue edit <番号> --add-label hidden`（または削除）。閉じ済みのコメントにも返信できる。モックで open/closed/hidden の表示と返信を試験済み。**制限**: 一覧の取得は最大500件（100件×5ページ）で、コメント数ぶんGitHubへ問い合わせる（返信は60秒キャッシュ）ので、数百件を超えたら取得数の上限やページごとの取得を検討する
- **注意（開発）**: `VITE_WORKER_URL` は `.env.production` にしかなく、**開発サーバーではコメントが取れず何も出ない**。確認するなら `VITE_WORKER_URL=https://anno-comments.anno117wiki.workers.dev bunx vitepress dev docs --port 5173`（`apps/wiki` で実行）。**WorkerのCORS許可元は 5173 と 4173 のみ**（`package.json` の既定ポート5201では取れない）。`.env.development` を作れば毎回の指定は不要（未作成・未依頼）
- **注意（作業の失敗から）**: ①Playwrightでの送信確認は、`**/workers.dev/...` のglobでは本物に届く。**`/workers\.dev/` の正規表現で全通信を横取りし、POSTは必ず偽応答にする**こと（これで本物のIssue #11を作ってしまい、ユーザーが閉じた）。②Pythonでファイルを書くときは `open(..., newline='')`（Windowsの既定だとLFがCRLFに変わり、差分が全行になる。一度起きて直した）。③確認用の `http-server` や `python -m http.server` を `docs/` で動かしたままにすると、`build:site` が `EBUSY` で失敗し、**`docs/` が空のまま残る**。ビルド前に止める。④`build:site` のあとフックが「docs/ に index.html が無い」と警告することがあるが、`[5/5] OK` と実ファイル（`ls docs/index.html`）で確認すれば誤検知（失敗したビルドの途中状態を見ていた）
- 運用メモ: Worker のデプロイは `cd cf-worker && env -u CLOUDFLARE_API_TOKEN bunx wrangler deploy`（Git Bash。**環境変数 `CLOUDFLARE_API_TOKEN`（閲覧数用の読み取り専用）が残っていると wrangler がそれを使い「No access to the specified service」で失敗する**。2026-11-27）。ログインが切れていたら、ユーザーが `! bunx wrangler login` を実行する（この環境は非対話で認証できない）。Wrangler は 4.105.0（4.154.0 が出ている）
- **未対応・ユーザー未依頼**: コメント投稿への「運営」名の拒否／返信のメンション（`@名前`）無害化／`page` の形式検証（2026-10-28の指摘と同じ残件）。Issue #10（Revさん）は返信済みでopenのまま（上記の運用変更で、closeしてもサイトに残るようになった。closeしてよい）
- **効果の確認結果**: IPごとの日次上限は本番で有効。**連投抑制（`POST_LIMITER`）は発動を確認できず**（`workers.dev` 上で効くかは公式ドキュメントに記載なし、不明。近似値で発動しなかっただけの可能性もある）。全体上限50件は本番未確認（モックでは確認済み）。残す・外すの判断はユーザー未決定（害は無いので現状は残してある）
- **未対応の指摘（低程度、ユーザー未依頼）**: `page` に長さ制限と形式の検証が無い／`@ユーザー名` の無害化が無く、投稿に他人のメンションを入れると通知が飛ぶ／本文に `**ページ**: /xxx` の行を書くと別ページのコメントとして表示させられる／GitHub への fetch に try/catch が無い（失敗時にCORSヘッダー無しの既定エラー）／公開GETが一覧をキャッシュせず、連打でGitHub APIの枠を消費しうる（コメント0件の今は影響小）／CSP などのヘッダーを付けられない（GitHub Pages の制約。クリックジャッキングは可能だが実害は小さい）
- **未確認**: Worker の `GITHUB_TOKEN` の権限範囲（Issues の読み書きだけの、このリポジトリ限定の fine-grained トークンかを GitHub の設定画面で確認したい。classic の `repo` 権限だと漏えい時の被害が大きい）、トークンの期限（切れるとコメント機能が止まる。調査メモ `docs-notes/a3-github-token-investigation.md`、ローカルのみ）、Cloudflare 側の設定（WAF・アクセスログ・KV使用量）

### PCの更新と依存パッケージ（2026-10-28）
- 依存を更新済み（2026-12-20: vue 3.5.48・vite 8.4.4・@vitejs/plugin-vue 6.1.2・@playwright/test 1.66.1）。**見送り（安定優先）**: TypeScript 7・vue-tsc 3・@types/node 26。`bun audit` の指摘は間接依存（主に VitePress 1.6.4 内部の旧 vite/esbuild）で、公開サイトは静的ファイルなので影響なし。VitePress 2.0 が正式版になったら移行を検討。月1回ほど `bun audit` を見る（`bun audit fix` は未実行）。詳細はアーカイブAT節

## 保留・未解決（従来の持ち越し）

- `Kirjokansi`（GUID160494）は変更（NPC受動交易限定）が一次ソースに未反映のため`caution`継続。`Taludas/Anno-117-Item-Inspector`の更新待ち
- **建物アイコンは2026-10-06に153件を復元済み**: `b8983bd`（2026-09-11）が「画像の実体が無い」として154件の割り当てを消していたが、画像は `apps/wiki/docs/public/icons/buildings/` に実在していた（誤判定）。4件（`albion_mirror_factory`・`charcoal_burner`・`coal_mine`・`albion_coal_mine`）は2026-11-25にアイコンを設定済み。**画像の有無は必ず wiki 側のフォルダで確かめること**（`packages/shared/public/icons/buildings/` は計算機用の19枚だけ）。分類（公共・奇観・祭壇など）は `buildings.data.ts` がアイコン名の接頭辞から決めるため、アイコンを外すと分類も「生産」に化ける
- **アイコン入手の方針（2026-11-24 に更新）**: スキルツリーのノードアイコンは、PC版から取り出して設置済み（上の第76版）。建物4件のアイコンも2026-11-25に対応済み。ただし PC版（Steam）が入り、RDA（`ui.rda`）からアイコンを取り出せるようになった（専門家アイコン58件を2026-11-22に追加済み。手順は第74版の記録＝アーカイブBG節）。新規のアイコン入手は提案してよい
- **要注意**: `buildings-effects.json`/`techs.json`のDLC02手編集データは一次ソース未反映のまま。一次ソース更新→`apply-skilltree-connections.py`再実行時は手編集値との差分を必ず確認
- **未解明（優先度低・実害なし）**: スキルツリーページの旧CLS問題の根本原因
- **未調査**: v2.0.0.1で削除された3件のアイテム（GUID106844／106846／42057）
- 競馬場(`hippodrome`)の**建設フェーズ材料**の実照合は、ユーザーが実機で確認済み（2026-10-17、問題なし。輝きバフ10段階と効果値は`/wiki/splendor`で対応済み）。持ち越し（未着手）: C-1【低】スキルツリー結合3件の effectEn が2文のまま（意図的）
- **【2026-11-13 に第44〜49版の記録をアーカイブAS節へ移すとき、未完了のものをここへ持ち越した】** 古い記録を読むときはAS節を見る
  - 未確認のまま: ミウトのネズミ-80%と入手先（クエスト「パンドラのアンフォラ」）／水路の水溜めの健康+1（画面の説明は火災安全度のみ）／ファームランド=農地の対応／ナツメヤシ農場の2つ目の維持費（画面で4。表に未掲載）／ティランナの強化後（ユーザーが未所持）
  - 確かめる: カンディス・ヘロン・デキムスの役割欄を画面の紹介文と照らす／スキルツリーの飾り枠（繰り返し研究できる14件）の実際の画面での見え方（ユーザー確認待ち）
  - ユーザー判断待ち: 書記の前提条件（奉唱巫女1人以上）を `wiki/population.md` に書くか（昇格条件の確認が済んでから）／計算機のアイギュプト選択時の注記を、照合できたら外す／信仰神ページの全般的な「実機未確認」注記を、実機で確かめた分から順に外す
  - 決定済み（やらない）: アクイラの強化条件の文面は今のまま（2026-11-07）／PC版の無料入手は見送り（2026-11-08）／アイテム一覧のソートは実装しない（2026-11-10）
- **【2026-11-13 に「次セッションのミッション」を整理したとき、未完了のものをここへ持ち越した】** 元の記述はアーカイブAT節
  - 日本語名: クエスト・決定・生垣は2026-11-24に公式名を確認済み（鉄と炎の祭り・健康そのもの・生け垣）。「護衛契約」「信仰の比較」は未確認だが、サイト本文に載っておらず影響しないので課題から外した。アイテム: クララ・トゲイルの「同一のヴィラまたはオフィキウムに」の部分は類推で未確認／マイオ・トゥルヌス（160081）の追加産出が鉄鉱山に付くことが `items-full.json` に未反映／分類「財政」49件のうち実機で確認したのは8件／エウリュレオーニス（156729）の強化条件「建設: 歩兵 3以上」は、数える範囲が不明（「建設:」を外して「未確認です」を付ける案はユーザーの返事待ち）
  - 来訪者イベントの入手確率と Codex Romana の食い違い: **2026-11-17 午後に解決**（第62版の節）／宣伝: **当面しない（ユーザー決定 2026-11-17）**。提案しない
  - 方針: 検索の title の「アノ117」「攻略」は変えない（流入のほぼ全てが指名検索）。ヒエロの成長途中の4パラメーターはストーリーで変わるので確認項目にしない
  - 低優先度の未着手: 計算機の `icons/` サブフォルダと `skill-*.png` の圧縮／計算機の初期ロードで `data/items/*.json` 64件を個別に取っている件／wiki 全ページの CLS 0.034（合格域）／計算機のモバイル版の見た目の目視／Julia（ユリア）の取得先除外（`NPC_NAME_EXCLUDED`）とGUID90573「花形の潜り手」の入手方法は不明のまま

## セッション開始時の確認事項【削除禁止】

### ピア・役割確認
- **単独セッションが基本**（2026-10-06決定、CLAUDE.md「セッション体制」）。単独のときは役決め・peer通信をせず、以下の並列用の項目は飛ばしてよい
- 3セッション並列作業の場合、`list_peers(scope=repo)` で既存ピアの役割を確認してから作業着手
- **役割が確定するまで実作業を開始しない**（役決め完了 = set_summary に役名のみ残った状態）
- 同一ファイルへの競合を避けるため、着手前に担当範囲を家老へ確認・報告すること
- 役割: 家老（采配）・侍（実装/ビルド）・忍者（調査/検証）・隠密（補佐・4番手）
- **このファイルを編集する際は「セッション開始時の確認事項」セクションを消さないこと**（隠密が管理）

## 注意点（変わらず有効・今回追加分含む）

### ネットワーク（2026-10-30追加、詳細はアーカイブAI節の末尾）
- この環境は、NordVPN のスプリットトンネリング（選択したアプリだけ VPN を通る）で通信している。**リストに無いアプリは外に出られない**。`git push` / `gh` / `bun` / `node` / Tailscale / Claude Code は登録済み。`curl.exe` と PowerShell は未登録なので、コマンドからの接続確認は通らない（WebFetch は通る）。
- push が `Failed to connect to github.com:443` で失敗したら、まず NordVPN のリストと、「LAN上で非表示のままにする」がオフか、を確認する。
- Tailscale は `accept-routes=false`。オンに戻すと、NAS（192.168.11.200）へLAN内で届かなくなる。

### ビルド
- 必ず `bun run build:site`（wikiも含む全ビルド）
- **【2026-11-12追加・重要】浅いクローン（クラウドのセッション等）で `build:site` すると、sitemap の最終更新日（lastmod）が狂う**。lastmod は各ページのソースの最終コミット日から作る（`config.ts` の `gitLastModified`）ため、履歴が浅いと、それより前に更新されたページが「手元で最も古いコミットの日付」になる。2026-11-12 のクラウドのセッションでは、`1eda435`〜`b984330d` の公開版で35ページ中20ページが「2026-11-12T10:22:34」になっていた（履歴を取り寄せて作り直し、正しい日付に戻した）。**ビルド前に `git rev-parse --is-shallow-repository` を見て、true なら `git fetch --depth=2000 origin master`**
- **【2026-11-12追加】build:site の検査 `[5/5]` に3つ追加**: (1) 更新履歴 `updates.json`（`scripts/check-updates-log.ts`）: 日付 YYYY-MM-DD・種類 post/fix・タイトル・説明が必須、リンクは任意だがあればサイト内の実在ページ、同じ日付・タイトルの重複なし、**新しい順（新しい項目は先頭に足す）** (2) 各ページのタイトルと説明文（`scripts/check-page-meta.ts`）: 空・ほかのページと同じ、はエラー。404 と google の確認用ファイルは対象外。直すのは各 .md の frontmatter (3) 計算機の翻訳キー（`scripts/check-i18n-keys.ts`）: ja/en の片方にしかないキー・空の値はエラー。直すのは `packages/shared/public/i18n/locales/`。OK 時の表示は「計算機のデータ 160件・画像の参照 2404件・翻訳キー 334件」「更新履歴 91件・ページのタイトルと説明文 35件」
- **【2026-11-12追加】Windows 以外でビルドすると、アイギュプトの商品・労働力のアイコン36件が `docs/icons/goods/` から消える**。`apps/wiki/docs/public/icons/goods` は、Windows の開発PCでは `packages/shared/public/icons` へのシンボリックリンクだが、Git には普通のフォルダとして入っている（`aegyptus_*.png`・`aegyptus.webp`・`chanter.png`・`gymnasiarch.png`・`potter.png`・`scribe.png`・`thresher.png` は `packages/shared` 側にしか無い）。クラウドなどで取り出すとこれらが入らず、ビルド後の `git status` に `D docs/icons/goods/...` が並ぶ。**2026-11-12 から `check:site` が検出する**（Git に登録済みの `docs/` の画像が消えていたらエラー。`assets/` は対象外。意図して消す画像は `git rm` で登録から外す）。さらに `scripts/check-calculator-data.ts` で、計算機が画面で読み込む JSON（必須5件の実在・全160件が読めるか・商品一覧が指す生産チェーンのファイル）と、データが指すアイコン（商品一覧・生産チェーンの各段・建設費/維持費の資材・アイテム対応表。約2,400件）の実在も調べる。新しく足したアイコンの置き忘れもここで止まる。Wiki 側の画像はページ生成時に HTML の `src` に出るので、従来のリンク切れ検査で守られている。**同日に根本対策済み**: Git 側の `apps/wiki/docs/public/icons/goods/` に36件を足し、`packages/shared/public/icons` と同じ250件にした。**今後 `packages/shared/public/icons` にアイコンを足したら、`apps/wiki/docs/public/icons/goods/` にも同じファイルを置いて `git add -f` する**（`.gitignore` でこのフォルダは無視されているため `-f` が要る。`public/images` と同じく両方のパスを追跡する運用）。忘れると Windows 以外のビルドで再発する。再発したら、ビルド後の `git status` に `D docs/icons/goods/...` が並ぶ
- ビルド後に「`docs/` に index.html・wiki・calculator がない」というフックの警告が毎回出るが、2026-10-17に4回とも誤検知だった（実ファイルあり・`check:site` OK）。警告が出たら `ls docs/index.html docs/wiki docs/calculator` と `bun run check:site` で実物を確かめる（2026-10-21にも複数回出たが誤検知）
- **Bashツールを並列で呼ぶと、片方の `cd` で作業場所がずれ、`bun run build:site` が「Script not found」で失敗することがある**（2026-10-21）。ビルドは単独の呼び出しで、`cd /c/Users/kojif/Desktop/anno_db2 && bun run build:site` とする
- Windowsのコンソール出力で日本語が文字化けして見えても、ファイルがUTF-8なら実体は壊れていない。確かめるときは `grep` で目的の文字列を探し、置換文字（U+FFFD）が0件か調べる。`cut -c` は日本語をバイトで切るので、確認用でも使わない
- 翻訳キーを追加した直後は、公開から約10分（GitHub Pagesのキャッシュ）古い `ja.json` が残り、画面にキー名がそのまま出ることがある。故障ではない（アーカイブY節）
- build:site は最後の `[5/5]` で `docs/` を自動検査する（必須ファイル・sitemapの実ファイル・サイト内リンク切れ。2026-10-06追加、`scripts/check-site.ts`）。問題があれば exit 1 で止まる。検査だけなら `bun run check:site`。拡張子なしのリンク（`/wiki/items` 等）は GitHub Pages が `.html` を補うため正常扱い
- sitemap の lastmod はソース.mdの最終コミット日から作るため、**ソースをコミットする前にビルドすると1つ前の日付になる**（2026-10-06に4ページ分のずれを再ビルドで解消）。気になるときはコミット後にもう一度ビルドする
- devサーバ(`bun run dev:wiki`)はCSRのためSPA遷移・アンカースクロールの検証には向かない。本番相当の検証は `bun run preview:wiki` を使う
- `bun run preview`はファイルを再ビルドしても、古いプロセスがポートを掴んだままだと404が出る。**再ビルド後は必ずプレビューを止めて起動し直す**。Windowsでは`PowerShell`ツールで`Get-NetTCPConnection -LocalPort 4173 -State Listen`→`Stop-Process -Id <OwningProcess> -Force`で確実に停止
- GitHub Pagesの本番デプロイ確認は `gh run list --repo anno117-wiki/anno117-wiki.github.io --limit 5`。push直後は前回の実行が先頭に出るため、`headSha`で今回分を選んで待つこと
- **`docs/`をローカルサーバー（`python -m http.server`等）で配信中に`build:site`すると`EBUSY: rm docs`で失敗する**。サーバーを止めてからビルドする
- Lighthouseのローカル実行: `CHROME_PATH="C:/Users/kojif/AppData/Local/ms-playwright/chromium-1223/chrome-win64/chrome.exe" npx -y lighthouse@12 <URL> --only-categories=performance --output=json --output-path=<file> --chrome-flags="--headless=new" --quiet`（既定はモバイル、`--preset=desktop`でデスクトップ）。**`python -m http.server`は非圧縮配信のため、ローカルのスコアは本番より大幅に低く出る**。判断は本番URLで計測すること
- **見た目比較の罠**: この開発PCには Noto Sans JP がインストール済み（`C:\Windows\Fonts\NotoSansJP-VF.ttf`）。フォントの比較をするときは、フォント指定からNotoを外さないと一般的なWindows（游ゴシック）の見え方にならない

- 更新履歴 `updates.json` の先頭5件が全ページのフッター付近に表示される（`GitHistory.vue`）。1件足すと5件目のリンクが外れ、`check:site` のサイト内リンク数が減るが正常（2026-10-20）

### VitePress / Vite
- 日本語文字の直後の `**太字**` 記法は機能しない → `<strong>` タグを使う
- SPA遷移後のアンカースクロール: `useRoute()`にhashは無い。`useData()`のhashを使い、`setTimeout(100ms)`でVitePress自身のスクロール処理に勝つ必要がある
- モバイル用sticky要素の`top`は固定値`var(--vp-nav-height)`ではなく`var(--local-nav-height, var(--vp-nav-height))`を使うこと
- PC/モバイルでDOMを両方生成しCSSで出し分けるページ（items.md/goods.md/production-chains.md）で、`#id`アンカーを提供する場合は`id`を重複させず`data-anchor`属性にし、画面幅に応じて表示中(`offsetParent !== null`)の要素へJSで`scrollIntoView`する
- VitePressのデータローダーからnamed exportは不可（`export default { load() }`のみ）。新ページ(patrons/splendor)もこの形
- グローバル登録するVueコンポーネントは `apps/wiki/docs/.vitepress/theme/index.ts` の `enhanceApp` に足す（PatronDetail / GoodsProducers など）
- **ただし大きなデータ（JSON・データローダー）をimportするコンポーネントはグローバル登録しない**。グローバル登録すると全ページ共通のtheme chunkに入り全ページが読み込む（`BuildingsTable`がこれで404KBになっていた、アーカイブV節）。使うページの`<script setup>`で個別にimportする

### スマホの表（2026-11-12追加。スマホからの閲覧が多いため、表は横スクロールさせない方針）
- **方針**: スマホ（iPhone 13 幅 390px、本文は約366px）で表を横にはみ出させない。PC（960px以上）の表示は変えない。モバイル判定はどこも `@media (max-width: 959px)` に揃える
- **表の形ごとの使い分け**（新しい表を足すときもこれに従う）
  - 2〜4列で短い表: そのままでよい。スマホではセルの左右の余白が8px（`custom.css` モバイル節 (3) の直後）
  - **列が多い、または中身が長い表 → カード表示 `stack-table`**: 表を `<div class="stack-table">` で囲む（Markdown の表は前後に空行を入れる。HTML の表・`v-for` の表も可）。スマホでは1行を1枚のカードにし、1列目がカードの見出し、2列目以降は「列の見出し＋値」になる
    - CSS: `custom.css` のモバイル節 (5)。見出しは `td::before { content: attr(data-label) }` を左に float し（幅7em）、値は右側で折り返す
    - 列の見出しは `Layout.vue` の `labelStackTables()` が `thead th` の文字を各セルの `data-label` に写す（`onMounted` と `onContentUpdated` で実行）。**クライアント側で付けるので、ページ生成直後のHTMLには `data-label` が無い**。表の中身を後から Vue で差し替える（絞り込み等）表には向かない
    - 使用中: 軍事ガイド（戦闘性能・コスト・ユニットの4分類）、信仰神（祭り）、輝き（競馬場・円形闘技場・レース適性）、DLC02（来訪する専門家の確率・名声とレア度の確率の重み）、DLC03（生産施設・キャラクター）、アイテム一覧（対象の総称と内訳）
  - **行が多く数値を比べる表 → スマホ用の別の表を出す**: PC用とスマホ用の2つを描き、CSSで切り替える。例: 信仰神の信仰値の表（`PatronDetail.vue` の `milestone-wide` / `milestone-tall`。スマホでは行と列を入れ替える）、街の状況の属性効果（`city-status.md` の `cs-wide` / `cs-tall`。スマホでは2つの表に分け、見出しを短くする）
  - **絞り込み・並べ替えのある大きな一覧 → 部品の中でカード表示を持つ**: 建物データ（`BuildingSpecsTable.vue` の `bs-cards`。1119px以下）、建物効果（`BuildingsTable.vue` の `bt-cards`。スマホでは並べ替えメニュー `bt-sort-mobile` を出す）。商品一覧・生産チェーン一覧・アイテム一覧もスマホでは別表示
  - 札やアイコンを並べるセル: 折り返しを許す（商品需要逆引きの住民層の札。`custom.css` で `white-space: normal`）
- **ページ内リンクの id に注意**: PC用とスマホ用で同じ行を2回描くときは、id を片方にだけ付ける（`BuildingsTable.vue` は `isMobile` で、スマホはカード、PCは表の行に付ける）。同じ id が2つあるとリンクで飛ぶ先がずれる
- **確かめ方: `bun run check:mobile`**（`scripts/check-mobile.ts`、2026-11-12 新設。スキル `mobile-check` が手順）。`build:site` で作った `docs/` を Bun の静的サーバーで配信し、Playwright で全ページを開いて、表ごとの「見えている幅（clientWidth）と中身の幅（scrollWidth）の差」とページ全体の横ずれを数える。約1分。`--device "Galaxy S8"`（360px）でも確かめる。`--page`・`--screenshots`・`--all`・`--threshold` あり。はみ出しがあれば終了コード1。クラウドでは `/opt/pw-browsers/chromium` に切り替えて動く
- **2026-11-12 の結果: iPhone 13（390px）・Galaxy S8（360px）とも、はみ出す表は0個**。初回に「0個」と報告した時の測り方（表の幅を本文の枠の幅と比べた）は甘く、check:mobile で測り直すと8個（10〜34px）残っていた。サイト全体のスマホの最小幅を、1列目 6em→5em・長文セル 14em→10em に下げ、見出しの長い2表（輝きのしくみ・アイギュプトの段階）を `<div class="wrap-head">`（見出しとセルの折り返しを許す）で囲んで解消。iPhone SE 初代（320px）は対象外

### 生成スクリプト運用
- `tools/generate-goods-list.ts` / `generate-items-list.ts` は 2026-12-21 に削除（流すと list.json が壊れていた）。list.json・item-compatibility.json は手で保守する
- **アイテムの入手先の区分・相手は `tools/build-item-source-kinds.py` で作る**（2026-12-20追加。`item-source-kinds.json`・`item-source-owners.json`）。アイテムの元データを更新したら流す。取得先の文からは作らない（11件以上は畳まれていて内訳が読めない）。
- **アイテムの入手先のクエスト名は `tools/normalize-item-quest-sources.py` で最後にそろえる**（2026-11-18 夜追加。`build-items-ja.py`・`apply-items-v3.py`・`build-quests-data.py` のあとに流す）
- `tools/build-items-ja.py`は一次ソース参照先を`v2.1`。`caution`フィールドは手動追記のため再実行のたびに消える（Tiranna/Laevinus/Kirjokansiは再実行後に手動で戻す）
- 同スクリプトの`source`（取得先）解決ロジック（2026-09-24追加、アーカイブQ節参照）は`NPC_NAME_JA`/`FESTIVAL_NAME_BY_GUID`/`ENDGAME_TECH_JA`等の辞書はコード内に確定値として書いてあるため、再実行しても消えない（`caution`とは違い手動で戻す必要はない）。新しいDLCでNPC・祭り・エンドゲーム技術が追加されたら辞書に追記すること
- `apply-skilltree-connections.py`はguid一致時にconnections等を無条件上書き。`_local/skilltree-full-data.json`をDLC対応版に更新しないまま実行しない
- **`tools/build-buildings-data.py`は既存の建物の効果値を更新するだけで、新しい建物は追加しない**。新規は`buildings-effects.json`に手で追加し、同スクリプトの`ID_TO_GUID`にも登録する（今回の炭鉱・炭焼き師がその例）
- **建物効果の全件照合（2026-10-06）**: 公式v2.1と突き合わせ、効果値の誤りは無し。9建物を追加（ラティウムの鉄鉱山・溶鉱炉・瓦工房・武器工房・防具工房・石灰岩の採石場・大理石の採石場、アルビオンの花崗岩の採石場・地窯）。粉ひき所の維持費を-12に修正（実機確認済み）。採石場3件と地窯はアイコン画像なし。石灰岩の採石場のアルビオン版（GUID 5978、効果は同じ）は未追加
- **`skillBonuses`（スキルで追加される範囲効果）は `buildings-effects.json` に手で入れてある**（13スキル・13建物）。公式では `BuildingBuff` の `AdditionalFunctionalEffect` → `Effect` → 対象プール、配る元が `Tech` のもの。スキルを足すDLCが来たら同じ辿り方で追記する。祭り・信仰神・専門家・選択肢イベント由来の範囲効果は**載せない**（ユーザー決定）。野営地の行（`military_camp`）は公式の歩兵・騎兵・攻城部隊の野営地に当たるものとして「陣地戦略」を付けた
- **`tools/build-buildings-data.py` の参照先を `v2.1/assets.xml` に変更**（以前は6月の `config/export/assets.xml` で、v2.0以降の変更が入らなかった）。`MANUAL_IDS`（円形闘技場）は上書きしない。再実行して内容が変わらないことを確認済み。出力の改行はCRLFになるので、差分を見るときは内容で比べること。新しいデータ版が来たら、このパスを差し替える
- **今回追加した生成スクリプト**（いずれも`_local/anno-official-data/`が必要）: `build-patrons-data.py`（信仰神）/ `build-splendor-data.py`（輝き）/ `build-goods-producers.py`（石炭・金の生産元）。手書きの表示定義（`LOCAL2_DISPLAY`・`SPECIALS`・`PRODUCERS`）は実機確認済みの値のみ載せ、未確認は載せない方針
- **ツールの罠**: Write/ヒアドキュメントで`\uXXXX`のような文字エスケープを書くと実文字に展開されることがある（不可視のゼロ幅スペースがファイルに残る）。日本語の範囲指定などは**実文字で直接書く**

### データの扱い
- 公式データの数値と実機表示が食い違う場合は**実機を優先**し、公式の値は調査メモに残す。未確認の値は本文に「〜は未確認です」と書く（旧「要検証」。サイトには「公式データ」ではなく「ゲーム内データ」と書く。上の「サイト文言の見直し」）
- 公式データのGUIDはテンプレート名にスペース入り（`Production Marsh`等）や`SlotFactoryBuilding7`（鉱山系）など多様。名前が`Production`で始まるかで絞ると取りこぼす
- 生産施設の`CycleTime`は、記載のあるものは現行JSONの時間と一致(120/120件)。記載のない山系施設の標準は30秒

### 生産チェーン図（`ProductionChainSvg.vue`）
- ノード配置ロジック（葉ノード最長パス降順＋内部ノード最小行揃え）と矢印コーナー位置（到達ノード直前）は公式ツール準拠として確定済み。変更する場合は必ず公式ツール（Anno117Calculator等）のスクリーンショットと突き合わせる
- レイアウトの見た目に関する指摘は、どの要素（配置か接続線か）についてか早めに切り分けて確認する

### コメントWorker情報
- Worker URL: `https://anno-comments.anno117wiki.workers.dev`
- KV namespace: COMMENT_KV（id=b102b98e22de49729c8702ddc7abaae5）
- KV の無料枠（2026-11-27 時点の検索結果。公式ページ本文は未確認）: 読み取り10万回／日・書き込み1,000回／日。Worker のリクエストは10万回／日。リセットは毎日 UTC 0時。通知は「使用量の50%」で来る。キャッシュは全コメントを1キーに5分（`COMMENTS_CACHE_TTL`）。コメント（Issue）が約49件を超えると、キャッシュが切れたとき GitHub への通信が1リクエストの上限（50回）に近づく（今は4件）
- リポジトリ: anno117-wiki/anno117-wiki.github.io（Issues に user-comment ラベルで蓄積）

### 運用
- **単独セッションが基本**（契約がProのため。2026-10-06決定）。調査・実装・ビルド・コミットまで1セッションで行う。並列（家老・侍・忍者）はユーザーが起動プロンプトを貼ったときだけで、そのときに限り家老の「直接作業しない」制約が付く。ユーザーが実機(PS5)で確認した数値を提示する運用が多く、確認待ちの項目は「未確認です」と書いて残す（`unverified-items.md` にも足す）
- `.claude/settings.json` の「[家老警告]」フック（`git commit` やビルドのたびに警告を出していたもの）は2026-10-06に撤去した（ユーザー許可済み）。並列時の家老のガードは anno-roles mod（`/role 家老`）が担う

- **見た目や内容が変わる変更は、サイトの更新履歴 `apps/wiki/docs/.vitepress/data/updates.json` にも追記する運用**（新しい順・先頭に追加。`type` は `post`（追加）か `fix`（修正）、`link` はサイト内のパス）。2026-10-17分は7件追記済み。計算機の変更は `/calculator/` へのリンクの前例が無く、載せていない
- **Chrome（DevTools MCP）を使う前に、必ずユーザーへ知らせる**（ユーザーが自分で起動する。2026-10-17の依頼）。表示の確認だけなら、ヘッドレスの Playwright で足りる（`docs/` を `python -m http.server 4173` で配信 → `executablePath` にインストール済みの chromium_headless_shell-1223 を指定。アーカイブZ節）。`build:site` する前にサーバーを止めること（上の注意）

### 環境
- bun は 1.4.2（グローバル環境、2026-09-11時点）

