# -*- coding: utf-8 -*-
"""
計算機（apps/calculator）のアイテム生産性ブースト機能のデータを作る。

出典: ゲームの assets.xml(tools/assets_resolver.py・assets_items.py)
      名前・説明・レア度・ニッチは items-full.json

生成物:
  - packages/shared/public/data/items/{guid}.json （ProductivityUpgrade を持つアイテムのみ。毎回すべて置き換える）
  - packages/shared/public/i18n/locales/ja.json / en.json の specialists セクションを更新

対象は「生産性ブースト(ProductivityUpgrade)」を持ち、かつ Targets が商品(Goods)の
GUIDに解決できるアイテムのみ。解決できないものは計算機のブーストトグルとして機能しない
ため対象外とする（wiki側 items.md には引き続き掲載されるので情報が失われるわけではない）。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_items import load_item_catalog  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ITEMS_FULL = ROOT / "packages/shared/public/data/items-full.json"
PRODUCTIONS_DIR = ROOT / "packages/shared/public/productions"
ITEMS_OUT_DIR = ROOT / "packages/shared/public/data/items"
ICONS_DIR = ROOT / "packages/shared/public/icons/items"
JA_I18N = ROOT / "packages/shared/public/i18n/locales/ja.json"
EN_I18N = ROOT / "packages/shared/public/i18n/locales/en.json"


def build_guid_to_good_name() -> dict[str, str]:
    """生産チェーンJSONの guid -> 商品英語名（name）マップを構築する。"""
    mapping: dict[str, str] = {}
    for path in PRODUCTIONS_DIR.glob("*.json"):
        if path.name in ("list.json", "item-compatibility.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        # 途中の工程（農場・鉱山など）も、アイテムの対象になる。入れ子の中も全部たどる
        stack = [data]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            guid, name = node.get("guid"), node.get("name")
            if guid and name:
                mapping.setdefault(str(guid), name)
            stack.extend(node.get("input") or [])
    return mapping


def resolve_target_good_names(targets: list[int], assets, guid_to_name: dict[str, str]) -> list[str]:
    """アイテムの対象(建物や総称)から、生産チェーンにある商品の英語名を集める。"""
    names: list[str] = []
    for target in targets:
        for member in assets.expand(target):
            name = guid_to_name.get(str(member))
            if name and name not in names:
                names.append(name)
    return names


def productivity_of(resolver: Resolver, buffs: list[int]) -> float | None:
    """バフのうち、最初に見つかる生産性の増減(%)。無ければ None。"""
    for guid in buffs:
        buff = resolver.get(guid)
        if buff is None:
            raise SystemExit(f"バフが assets.xml に無い: {guid}")
        value = float(buff["v"].get("/FactoryUpgrade/ProductivityUpgrade/Value") or 0)
        if value:
            return value
    return None


def load_items_full() -> dict[str, dict]:
    data = json.loads(ITEMS_FULL.read_text(encoding="utf-8"))
    return {str(item["guid"]): item for item in data}


def main() -> None:
    guid_to_name = build_guid_to_good_name()
    items_full = load_items_full()
    existing_icons = {p.stem for p in ICONS_DIR.glob("*.png")}

    resolver = Resolver()
    catalog = load_item_catalog(resolver)

    generated: dict[str, dict] = {}
    skipped_unresolved: list[str] = []
    skipped_unlisted: list[str] = []

    for item in catalog["items"]:
        guid = str(item["guid"])
        value = productivity_of(resolver, item["effect"]["buffs"])
        if value is None:
            continue

        # サイトの専門家一覧に無いもの(クエストで付く負の効果など)は載せない
        if guid not in items_full:
            skipped_unlisted.append(guid)
            continue

        target_names = resolve_target_good_names(item["effect"]["targets"], catalog["assets"], guid_to_name)
        if not target_names:
            skipped_unresolved.append(guid)
            continue

        full = items_full[guid]
        display_name = full.get("nameJa") or full.get("nameEn") or f"#{guid}"
        icon_filename = f"{guid}.png" if guid in existing_icons else ""

        generated[guid] = {
            "displayName": display_name,
            "guid": guid,
            "description": full.get("description", ""),
            "iconFilename": icon_filename,
            "rarity": full.get("rarity", ""),
            "niche": full.get("niche", ""),
            "targets": [
                {"producedGoods": [{"name": name} for name in target_names]}
            ],
            "buffs": [
                {"FactoryUpgrade": {"ProductivityUpgrade": value}}
            ],
        }

    # 1件も作れないのは読み込みの失敗。旧データを消す前に止める
    if not generated:
        raise SystemExit("アイテムが1件も作れませんでした。assets.xml を確認してください")

    # 旧データを新データで置換
    ITEMS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in ITEMS_OUT_DIR.glob("*.json"):
        old_file.unlink()
    for guid, payload in generated.items():
        out_path = ITEMS_OUT_DIR / f"{guid}.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # i18n specialists セクション更新
    for i18n_path, name_key in ((JA_I18N, "nameJa"), (EN_I18N, "nameEn")):
        data = json.loads(i18n_path.read_text(encoding="utf-8"))
        specialists = data.setdefault("specialists", {})
        for guid in generated:
            full = items_full.get(guid, {})
            name = full.get(name_key)
            if name:
                specialists[guid] = name
        data["specialists"] = dict(sorted(specialists.items(), key=lambda kv: int(kv[0])))
        i18n_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"生成件数: {len(generated)}")
    print(f"items-full.json に無いのでスキップ(新しい専門家なら先に一覧へ足す): {len(skipped_unlisted)} -> {skipped_unlisted}")
    print(f"商品名未解決でスキップ: {len(skipped_unresolved)} -> {skipped_unresolved}")
    icon_count = sum(1 for v in generated.values() if v["iconFilename"])
    print(f"アイコンあり: {icon_count} / アイコンなし: {len(generated) - icon_count}")


if __name__ == "__main__":
    main()
