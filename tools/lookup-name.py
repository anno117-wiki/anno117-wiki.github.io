"""ゲーム内の名前の公式な日本語名と英語名を引く。

受け答えや本文でゲーム内の名前を書く前に使う(自分で訳すと公式の名前と食い違うため)。

使い方:
    python tools/lookup-name.py "Trading Post" 交易所      # 英語でも日本語の一部でもよい。まとめて引ける
    python tools/lookup-name.py aqueduct --limit 30

並びは、完全一致 -> 前方一致 -> 部分一致。同じ段では短い文言(名前らしいもの)が先。
"""
import argparse
import sys

from assets_texts import load_texts, strip_zw

MAX_WIDTH = 60  # 説明文は途中で切る


def match_rank(query: str, text: str) -> int | None:
    """0=完全一致 / 1=前方一致 / 2=部分一致 / None=当たらない"""
    text = text.casefold()
    if text == query:
        return 0
    if text.startswith(query):
        return 1
    return 2 if query in text else None


def search(query: str, pairs: set[tuple[str, str]]) -> list[tuple[str, str]]:
    query = query.casefold()
    found = []
    for en, ja in pairs:
        ranks = [(rank, len(text)) for text in (en, ja) if (rank := match_rank(query, text)) is not None]
        if ranks:
            found.append((min(ranks), en, ja))
    return [(en, ja) for _, en, ja in sorted(found)]


def one_line(text: str) -> str:
    text = ' '.join(text.split())
    return text if len(text) <= MAX_WIDTH else text[:MAX_WIDTH] + '...'


def main() -> int:
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='ゲーム内の名前の公式な日本語名と英語名を引く')
    parser.add_argument('words', nargs='+', help='英語名か日本語の一部')
    parser.add_argument('--limit', type=int, default=10, help='1語あたりの表示件数(既定 10)')
    args = parser.parse_args()

    try:
        english = load_texts('english')
        japanese = load_texts('japanese')
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1

    pairs = {
        (strip_zw(en).strip(), strip_zw(japanese.get(line_id, '')).strip())
        for line_id, en in english.items()
    }
    for word in args.words:
        found = search(word, pairs)
        print(f'[{word}] {len(found)}件')
        for en, ja in found[:args.limit]:
            print(f'  {one_line(en)} | {one_line(ja)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
