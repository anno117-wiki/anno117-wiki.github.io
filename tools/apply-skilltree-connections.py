#!/usr/bin/env python3
"""
skilltree-full-data.json の connections/annoS/annoR を techs.json に付与する。

注意: guidが一致する場合、connections/annoS/annoRは無条件で上書きされる（新規追加guid分は
guidがnodes_by_guidに無ければスキップされ安全だが、既存guidの接続情報は上書きされる）。
_local/skilltree-full-data.json がDLC等の一次ソース更新に追従していない状態で再実行すると、
新しい接続情報が古い値で潰される恐れがあるため、実行前に
skilltree-full-data.json 自体をDLC対応版に更新済みか確認すること。
元データに無く、実機で確かめて足した接続は MANUAL_EDGES に書く（以前は techs.json を手で直していて、流すと消えた）。

実行: python tools/apply-skilltree-connections.py
"""
import json, sys
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).parent.parent
FULL_DATA = BASE / "_local/skilltree-full-data.json"
TECHS_JSON = BASE / "apps/wiki/docs/wiki/techs.json"
# 元データ(anno.land)に無いが、実機の研究画面で線を確かめた接続（2026-11-05。08e4f895）。
# 元データの接続を並べたあとに付ける（手で足していた頃の並びのまま）
MANUAL_EDGES = [
    ("37863", "81184"),  # 大地の血 - 湿地研究
    ("38713", "81196"),  # 税金街道 - 神殿の職員
]

# ---- ロード ----
full = json.loads(FULL_DATA.read_text(encoding="utf-8"))
techs_data = json.loads(TECHS_JSON.read_text(encoding="utf-8"))

nodes_by_guid = {n["guid"]: n for n in full["nodes"]}
edges = full["edges"]

print(f"Input: {full['node_count']} nodes / {full['edge_count']} edges", file=sys.stderr)

# ---- edges → 各 guid の connections リスト（無向 → 双方向） ----
connections: dict[str, list[str]] = defaultdict(list)
converted = 0
for a, b in edges:
    if a not in nodes_by_guid or b not in nodes_by_guid:
        print(f"  WARNING: edge ({a},{b}) に unknown guid", file=sys.stderr)
        continue
    connections[a].append(b)
    connections[b].append(a)
    converted += 1

print(f"Converted edges: {converted}/{full['edge_count']}", file=sys.stderr)
if converted != full["edge_count"]:
    print("ERROR: 取りこぼしあり。中断します。", file=sys.stderr)
    sys.exit(1)

# ---- techs.json に付与 ----
techs = techs_data["techs"]
manual: dict[str, list[str]] = defaultdict(list)
known = {t.get("guid") for t in techs}
for a, b in MANUAL_EDGES:
    if a not in known or b not in known:
        print(f"ERROR: MANUAL_EDGES ({a},{b}) が techs.json に無い。中断します。", file=sys.stderr)
        sys.exit(1)
    manual[a].append(b)
    manual[b].append(a)
updated = 0
not_found = []

for tech in techs:
    g = tech.get("guid")
    if not g or g not in nodes_by_guid:
        continue
    node = nodes_by_guid[g]
    changed = False

    tech["connections"] = sorted(connections.get(g, [])) + [x for x in manual.get(g, []) if x not in connections.get(g, [])]
    tech["annoS"] = node["annoS"]
    tech["annoR"] = node["annoR"]
    changed = True

    if changed:
        updated += 1

for g in nodes_by_guid:
    if not any(t.get("guid") == g for t in techs):
        not_found.append(g)

print(f"Updated techs: {updated}", file=sys.stderr)
print(f"Full-data nodes not in techs.json: {len(not_found)}", file=sys.stderr)
if not_found:
    print(f"  Missing guids: {not_found[:10]}", file=sys.stderr)

# ---- 統計確認 ----
total_connections = sum(len(t.get("connections", [])) for t in techs)
print(f"Total connection entries: {total_connections} (元データ {converted * 2} ＋ 手で足した {len(MANUAL_EDGES) * 2} ＋ DLC分)", file=sys.stderr)

# ---- 書き出し ----
TECHS_JSON.write_text(
    json.dumps({"techs": techs}, ensure_ascii=False, indent=2) + "\n",  # 末尾の改行は、techs.json を書くほかのスクリプトにそろえる
    encoding="utf-8",
    newline="\n",
)
print(f"Wrote {TECHS_JSON}", file=sys.stderr)
