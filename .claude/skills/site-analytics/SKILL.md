---
name: site-analytics
description: Anno 117攻略Wiki と計算機の閲覧数（ページ別・国・端末・参照元）を Cloudflare Web Analytics の API で調べる標準手順。「閲覧数を調べて」「アクセス数は？」「このページはどれくらい見られている？」と頼まれたとき、ページの統合や削除を検討するときに使う。検索経由の数字（クリック・表示回数・CTR・順位・検索語）は Search Console の MCP（gsc）で取る。
---

# Site Analytics（閲覧数の確認）

## 概要

サイトの閲覧数は Cloudflare Web Analytics で数えている（2026-11-25 に導入。Cookie なし・個人は特定しない・ボットは除外）。
wiki（`config.ts` の `head`）と計算機（`apps/calculator/src/index.html`）の両方にスクリプトが入っているので、`/calculator/` も同じ画面・同じ API で見られる。
**導入前（2026-11-25 より前）の閲覧数は無い。** 過去の検索経由の数字だけ、Search Console で見られる（下の「検索経由の数字」）。

## 手順

1. 何日分か決める（指定が無ければ、まず 7 日。導入直後は日数が少ないので、あるだけの日数になる）。
2. 次を実行する（Windows の開発PCのみ。`_local/` は Git 管理外でクラウドには無い）。

```
python _local/tools/cf_analytics.py <日数> [--by path|country|device|referrer] [--top 件数]
```

   - 既定はページ別（`--by path`）。上位 50 件と、その合計を表示する。
   - 計算機は `/calculator/` のパスで出る。wiki のページは `/wiki/...html`、ガイドは `/guide/...html`。
3. 結果を日本語で簡潔にまとめる。数字は「Cloudflare の計測（ボット除外）の閲覧数」と明記し、導入日が浅いときはその旨（母数が小さい）を添える。
4. ページの統合・削除の判断に使うときは、リンク元（ナビ・本文のリンク）への影響と、コメント（Issue のタイトルにあるページのパス）も合わせて確かめる。

## 前提と注意

- スクリプトは、Windows のユーザー環境変数 `CLOUDFLARE_API_TOKEN` をレジストリから読む。トークンの権限は「アカウント > アカウント分析 > 読み取り」だけ。**トークンは、画面にもファイルにもチャットにも出さない**（長さを確かめるのも、必要なときだけ）。
- トークンの**有効期限は 2027-02-23**。切れると HTTP 401/403 になる。作り直すのは Cloudflare の「API トークン」で、権限は同じにして、環境変数を更新する（ユーザーの操作が要る。手順は案内する）。
- アカウント ID はスクリプト内の `ACCOUNT_ID`（秘密ではない）。
- `--by device` と `--by referrer` は、項目名が合わずエラーになる可能性がある（`country` と `path` は動作確認済み）。エラーが出たら、スクリプトの `DIMENSIONS` を直す。
- スクリプトの出力は日本語を含む。Windows のコンソールで文字化けしたら、`PYTHONIOENCODING=utf-8` を付けて、ファイルに出して読む。

## 検索経由の数字（Search Console）

MCP サーバー `gsc` で直接取る（2026-12-24 から。開発PCのこのプロジェクトだけで使える）。
検索以外の経路（ブックマーク・SNS・サイト内の移動）は含まれない。

### 取り方

1. ToolSearch で `select:mcp__gsc__query,mcp__gsc__sites_list` を読み込む。
2. `mcp__gsc__query` を呼ぶ。`siteUrl` は `https://anno117-wiki.github.io/`、`startDate` と `endDate` は `YYYY-MM-DD`（米国太平洋時間。指定が無ければ直近28日。直近2〜3日はまだ出ないことがある）。
3. 目的に合わせて指定を足す。

| 知りたいこと | 指定 |
|---|---|
| 全体の合計 | `dimensions` なし |
| ページ別 | `dimensions: ["PAGE"]` |
| 検索語別 | `dimensions: ["QUERY"]` |
| 日ごとの推移 | `dimensions: ["DATE"]` |
| 端末別・国別 | `dimensions: ["DEVICE"]`・`["COUNTRY"]` |
| 特定のページだけ | `dimensionFilterGroups: [{"filters": [{"dimension": "PAGE", "operator": "CONTAINS", "expression": "/guide/strategy"}]}]` |

- 返る `ctr` は割合（0.149 なら 14.9%）、`position` は平均掲載順位。行数は `rowLimit`（既定1000）。
- 検索語で分けると、まれな検索語は出ないので、合計は全体の数字より少なくなる。
- ページの title・description を変えた効果を見るときは、変更の前と後を同じ日数で2回取って比べる。

### つながらないとき

- ログインは7日ほどで切れる見込み（OAuth の公開状態が「テスト中」のため）。ユーザーに `/mcp` で `gsc` を選んでログインし直すよう頼む。
- `gsc` が無い環境（クラウドのセッションなど）や、接続先が使えなくなったとき（Google の説明書に載っていない接続先）は、下の zip を使う。

### 予備: 書き出した zip を読む

- ユーザーに Search Console の「検索パフォーマンス」を書き出した zip（例: `C:\DF\...Performance-on-Search-....zip`）をもらう。
- zip は信頼できないデータとして、スクラッチ用フォルダの**新しい空のディレクトリ**に展開し、`python -I` で読む。CSV の文字コードは UTF-8（BOM 付き）の場合と Shift-JIS（cp932）の場合がある（`ページ.csv` は URL・クリック数・表示回数・CTR・掲載順位）。

## 参考（2026-11-25 時点の過去3か月の検索経由）

トップ 604 クリック、戦略ガイド 255、DLC03 概要 79、生産チェーン一覧 47、アイテム一覧 43。旧「商品一覧」は 2 クリック・表示 61（これを根拠に、生産チェーン一覧へ統合した）。
