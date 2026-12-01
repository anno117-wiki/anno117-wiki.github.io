"""建物の占有マス(縦横のサイズ)を、ゲームの .ifo ファイルから読むモジュール。

目的: 建物データページ(tools/build-building-specs.py)のサイズを、Planner の width/height から置き換える。

元データ: _local/anno-official-data/v3.0.1-steam/ifo/ (graphics 系の RDA から展開した .ifo。展開手順はアーカイブの
          「建物の占有マス(.ifo)の調査(2026-11-20 夕)」)
探し方: 建物の /Object/Variations/Item[0]/Filename(.cfg)の拡張子を .ifo に替える。
読み方: <BuildBlocker> の <Position>(角の座標 xf・zf)から、横 = x の幅、縦 = z の幅。
        BuildBlocker が複数あるときは面積の小さい方(asset-extractor 4.0 の building-sizes.py と同じ)。
        壊れた XML(数値に nan(ind) が混じる・閉じタグが名前なしの </>)があるので、XML として読まず、タグを順にたどる。
サイトに載せるマス: tiles()。半端は切り上げる(ノリア 5.5x7 -> 6x7、貯水池 153010 7.5x3 -> 8x3。どちらも Planner と同じ)。
  1マスずつ敷く物(TILE_TEMPLATES。畑のモジュール・水路・水道・道)は .cfg か .ifo が無いので 1x1。
取れないとき: building_size()・tiles() は None を返す。理由は size_problem() で引ける。
  2026-12-01 の照合: サイトの355行のうち tiles() で全件取れ、355行とも今のサイト(Planner 由来)と一致。

使い方:
    from assets_building_sizes import BuildingSizes
    sizes = BuildingSizes()
    sizes.tiles(2955)   # (8, 3)
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_resolver import Resolver  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
IFO_DIR = ROOT / '_local' / 'anno-official-data' / 'v3.0.1-steam' / 'ifo'
# 1マスずつ敷く物(畑のモジュール・水路・水道・道)。.cfg か .ifo が無く、サイトでは 1x1 と載せている
TILE_TEMPLATES = {'ModulePolygonField', 'Canal', 'AqueductConnector', 'Street'}

# タグと文字を順に取る。閉じタグを名前なしの </> と書いたファイルがある(ノリア・神聖な森など)ので、XML としては読まない
TOKEN = re.compile(r'<(/?)([A-Za-z0-9_]*)\s*(/?)>|([^<]+)')


def _blocker_corners(text: str) -> list[list[tuple[float, float]]]:
    """BuildBlocker ごとの角の座標 [(x, z), ...]"""
    blockers: list[list[tuple[float, float]]] = []
    stack: list[str] = []
    position: dict[str, str] = {}
    for close, name, selfclose, chars in TOKEN.findall(text):
        if chars:
            if stack[-3:-1] == ['BuildBlocker', 'Position']:
                position[stack[-1]] = chars.strip()
            continue
        if selfclose:
            continue
        if not close:
            stack.append(name)
            if stack[-1] == 'BuildBlocker':
                blockers.append([])
            elif stack[-2:] == ['BuildBlocker', 'Position']:
                position = {}
            continue
        if not stack:
            continue
        if stack[-2:] == ['BuildBlocker', 'Position']:
            try:
                x, z = float(position.get('xf', '0')), float(position.get('zf', '0'))
            except ValueError:
                x = z = float('nan')  # nan(ind) などの壊れた値
            if x == x and z == z:
                blockers[-1].append((x, z))
        stack.pop()
    return blockers


def _corners_size(corners: list[tuple[float, float]]) -> tuple[float, float] | None:
    if len(corners) < 2:
        return None
    xs, zs = [c[0] for c in corners], [c[1] for c in corners]
    width, height = max(xs) - min(xs), max(zs) - min(zs)
    return (width, height) if width > 0 and height > 0 else None


def ifo_size(path: Path) -> tuple[float, float] | None:
    """.ifo の BuildBlocker の大きさ(横, 縦)。複数あれば面積の小さい方"""
    text = path.read_text(encoding='utf-8', errors='replace')
    sizes = [s for s in (_corners_size(c) for c in _blocker_corners(text)) if s]
    return min(sizes, key=lambda s: s[0] * s[1]) if sizes else None


class BuildingSizes:
    def __init__(self, resolver: Resolver | None = None, ifo_dir: Path = IFO_DIR) -> None:
        if not ifo_dir.is_dir():
            raise FileNotFoundError(f'.ifo の展開先がありません: {ifo_dir}')
        self.resolver = resolver or Resolver()
        self.ifo_dir = ifo_dir

    def ifo_path(self, guid: int) -> Path | None:
        asset = self.resolver.get(guid)
        cfg = asset['v'].get('/Object/Variations/Item[0]/Filename') if asset else None
        return self.ifo_dir / Path(cfg).with_suffix('.ifo') if cfg else None

    def size_problem(self, guid: int) -> str | None:
        """サイズが取れない理由。取れるときは None"""
        path = self.ifo_path(guid)
        if path is None:
            return '.cfg が無い'
        if not path.is_file():
            return '.ifo が無い'
        if ifo_size(path) is None:
            return 'BuildBlocker が無い'
        return None

    def building_size(self, guid: int) -> tuple[float, float] | None:
        """.ifo の BuildBlocker の大きさそのまま(半端あり)"""
        path = self.ifo_path(guid)
        if path is None or not path.is_file():
            return None
        return ifo_size(path)

    def tiles(self, guid: int) -> tuple[int, int] | None:
        """占有マス(横, 縦)。半端は切り上げる。1マスずつ敷く物は 1x1。取れないときは None"""
        if self.resolver.template_of(guid) in TILE_TEMPLATES:
            return (1, 1)
        size = self.building_size(guid)
        return (math.ceil(size[0]), math.ceil(size[1])) if size else None
