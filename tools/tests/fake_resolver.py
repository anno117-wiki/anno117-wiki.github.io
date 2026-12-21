"""テスト用の小さな Resolver（assets_resolver.Resolver と同じ読み方の一部だけを持つ）。

本物は _local/ の assets.xml を読むが、これは手で書いた辞書を返すだけなので、元データの無い環境（クラウド）でも動く。
assets: {GUID: (テンプレート名, {XMLのパス: 値}, 名前)}
"""


class FakeResolver:
    def __init__(self, assets: dict[int, tuple[str, dict[str, str], str]]) -> None:
        self.assets = assets
        self.raw = {guid: None for guid in assets}  # 本物は GUID -> XML 要素。テストでは有無だけを使う

    def template_of(self, guid: int) -> str | None:
        return self.assets[guid][0] if guid in self.assets else None

    def get(self, guid: int) -> dict | None:
        if guid not in self.assets:
            return None
        template, values, name = self.assets[guid]
        return {'template': template, 'v': values, 'name': name}
