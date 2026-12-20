// アイテムの効果・価格の表示用の整形（アイテム一覧と、取引相手別のアイテムのページで共有）

/** 1000以上の数を k・M で短く書く（1500→1.5k、1000000→1M）。値は丸めない */
export function fmtNum(n: number): string {
  if (n >= 1_000_000) return `${n / 1_000_000}M`
  if (n >= 1_000) return `${n / 1_000}k`
  return String(n)
}

/**
 * 効果や覚醒の条件の文を、読みやすい書き方に直す（元データは変えない）。
 * - 末尾の「: 」を消す（「…追加で生産: 」）
 * - 全角「：」と「：:」を半角「: 」にそろえる（「積荷による減速：-30%」「悪影響：: -10%」）
 * - 「。: 」の句点を消す（「ネズミの危険性を抑える。: -20%」）
 * - 値つきの「追加生産力：ゴマの生産力: +75%」は、「追加生産力: ゴマの生産力 +75%」にする
 * - 「追加の品物: 瓦 1/20」は、「追加の品物: 瓦 20サイクルに1t」にする（分子は全件1）
 * - 「必要名声: 5000」は「使用に必要な名声: 5000」、「必要な労働力: プレブスの労働力」は「必要な労働力の種類: プレブス」にする
 * - 「品物の置換: 銀 → 鉄」は「原料の銀を鉄に置き換える」、「範囲効果: お粥の供給が必要」は「効果の条件: お粥の供給が必要」にする
 * - 「名声を供給された劇場から提供する: +1」は「劇場の供給を受けると、名声 +1」にする
 *   （同じ供給元が続くときは1つにまとめる。例: 劇場の供給を受けると、収入 +2／名声 +0.5）
 * - 「ウェーダーの労働力も同量提供する」は「ウェーダーの労働力も、住居の労働力と同じ量だけ提供する」にする
 */
function tidyText(text: string): string {
  return text
    .replace(/^追加生産力：(.+): ([+-].*)$/, '追加生産力：$1 $2')
    .replace(/：:?\s*/g, ': ')
    .replace(/。: /g, ': ')
    .replace(/:\s*$/, '')
    .replace(/(追加の品物: (?:[^\s/]+ )?)1\/(\d+)/, '$1$2サイクルに1t')
    .replace(/^必要名声: /, '使用に必要な名声: ')
    .replace(/^必要な労働力: (\S+)の労働力$/, '必要な労働力の種類: $1')
    .replace(/^品物の置換: (.+) → (.+)$/, '原料の$1を$2に置き換える')
    .replace(/^範囲効果: (.+)の供給が必要$/, '効果の条件: $1の供給が必要')
    .replace(/^(.+)の労働力も同量提供する$/, '$1の労働力も、住居の労働力と同じ量だけ提供する')
}

const FERTILITY_RE = /^肥沃度: ([+-][\d.]+%)$/
const EXTRA_CAPACITY_RE = /^追加生産力：([^:]+)$/

/** 「追加生産力：ブドウの生産力」（値なし）と「肥沃度: +50%」を1つにする（→「追加生産力：ブドウの生産力 +50%」） */
function mergeExtraCapacity(list: string[]): string[] {
  const used = new Set<number>()
  const merged = list.map((text) => {
    const name = text.match(EXTRA_CAPACITY_RE)?.[1]
    if (!name) return text
    const at = list.findIndex((t, i) => !used.has(i) && FERTILITY_RE.test(t))
    if (at < 0) return text
    used.add(at)
    return `追加生産力：${name} ${list[at].match(FERTILITY_RE)![1]}`
  })
  return merged.filter((_, i) => !used.has(i))
}

/** 同じ供給元の「〇〇を供給された△△から提供する: +N」を、最初の位置で1つにまとめる（→「△△の供給を受けると、収入 +2／名声 +0.5」） */
const SUPPLY_RE = /^(.+)を供給された(.+)から提供する: ([+-].*)$/

function mergeSupplyEffects(list: string[]): string[] {
  const groups = new Map<string, string[]>()
  for (const text of list) {
    const m = text.match(SUPPLY_RE)
    if (m) groups.set(m[2], [...(groups.get(m[2]) ?? []), `${m[1]} ${m[3]}`])
  }
  const placed = new Set<string>()
  const result: string[] = []
  for (const text of list) {
    const m = text.match(SUPPLY_RE)
    if (!m) result.push(text)
    else if (!placed.has(m[2])) {
      placed.add(m[2])
      result.push(`${m[2]}の供給を受けると、${groups.get(m[2])!.join('／')}`)
    }
  }
  return result
}

/** 効果や覚醒の条件の文を表示用に整え、4桁以上の整数を k・M の書き方にする（小数・分数の分母はそのまま） */
export function fmtText(text: string): string {
  return tidyText(text).replace(/(?<![\d.])\d{4,}(?![\d.])/g, (m) => fmtNum(Number(m)))
}

const EXTRA_GOODS_PREFIX = '追加の品物: '

/**
 * 効果の一覧を1つの文字列にする。「追加の品物: 」が複数あるときは、最初の位置に1つにまとめる
 * （例: 追加の品物: ワイン 10サイクルに1t／蜂の巣 6サイクルに1t）。場所をとるので、見出しを繰り返さない
 */
export function fmtList(list: string[]): string {
  const texts = mergeSupplyEffects(mergeExtraCapacity(list)).map(fmtText)
  const extraGoods = texts.filter((t) => t.startsWith(EXTRA_GOODS_PREFIX)).map((t) => t.slice(EXTRA_GOODS_PREFIX.length))
  if (extraGoods.length < 2) return texts.join('、')
  const merged = EXTRA_GOODS_PREFIX + extraGoods.join('／')
  let placed = false
  const result: string[] = []
  for (const t of texts) {
    if (!t.startsWith(EXTRA_GOODS_PREFIX)) result.push(t)
    else if (!placed) { result.push(merged); placed = true }
  }
  return result.join('、')
}

export function fmtPrice(item: { price: string; obsidianPrice: number | null }): string {
  if (item.obsidianPrice !== null) return `黒曜石 ${item.obsidianPrice}`
  const p = item.price
  if (!p) return '—'
  const n = Number(p)
  if (!Number.isFinite(n) || n === 0) return p || '—'
  return fmtNum(n)
}
