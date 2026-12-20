// 取引アイテムの並べ替え（交易商別取引アイテムと、特定の取引相手から購入できるアイテムのページで共有）
import { ref, type Ref } from 'vue'

const RARITY_ORDER = ['ヒロイック', 'レジェンダリー', 'ユニーク', 'エピック', 'レア', 'アンコモン', 'コモン', 'クエストアイテム']

export const SORTS = [
  { key: 'rarity', label: 'レアリティ順' },
  { key: 'chance', label: '確率順' },
  { key: 'price', label: '価格順' },
] as const

type SortKey = (typeof SORTS)[number]['key']

interface SortableItem {
  nameJa: string
  rarityJa: string
  price: string
  tradeChances: Record<string, number>
}

/**
 * 並べ替えの状態と、並べ替えの関数を作る。
 * 選ぶと「高い順」、同じボタンをもう一度押すと「低い順」。同じ値のときは名前の五十音順。
 * `trader` は、確率を取り出す交易商の名前（見ている交易商）
 */
export function useTradeSort(trader: Ref<string>) {
  const sortKey = ref<SortKey>('rarity')
  const descending = ref(true)

  function chooseSort(key: SortKey): void {
    if (sortKey.value === key) descending.value = !descending.value
    else {
      sortKey.value = key
      descending.value = true
    }
  }

  const rarityRank = (i: SortableItem) => {
    const at = RARITY_ORDER.indexOf(i.rarityJa)
    return at === -1 ? RARITY_ORDER.length : at
  }
  // 価格が無いものは最後にする。コインと黒曜石は元データの価格（コイン換算）で比べる
  const priceValue = (i: SortableItem) => Number(i.price) || 0
  const chanceValue = (i: SortableItem) => i.tradeChances[trader.value] ?? 0

  /** 「高い順」の値の差（正なら a が後ろ）。レアリティは順位の小さい方が高い */
  const diff: Record<SortKey, (a: SortableItem, b: SortableItem) => number> = {
    rarity: (a, b) => rarityRank(a) - rarityRank(b),
    chance: (a, b) => chanceValue(b) - chanceValue(a),
    price: (a, b) => priceValue(b) - priceValue(a),
  }

  function sortItems<T extends SortableItem>(list: T[]): T[] {
    const sign = descending.value ? 1 : -1
    return [...list].sort((a, b) => sign * diff[sortKey.value](a, b) || a.nameJa.localeCompare(b.nameJa, 'ja'))
  }

  return { sortKey, descending, chooseSort, sortItems }
}
