import itemsFull from '../../../../packages/shared/public/data/items-full.json'
import productionListJson from '../../../../packages/shared/public/productions/list.json'
import jaJson from '../../../../packages/shared/public/i18n/locales/ja.json'
import buildingsEffectsJson from './buildings-effects.json'
import buildingSpecsJson from './building-specs-list.json'
// アイテムごとの使える地域。tools/build-item-regions.py で生成（効果の対象の建物がある地域）
import itemRegionsJson from './item-regions.json'
// アイテムの効果が掛かる建物の名前（総称・生産チェーンを建物に展開したもの）。tools/build-item-targets.py で生成
import itemTargetBuildingsJson from './item-target-buildings.json'
// 「対象の総称と内訳」の表。tools/build-item-targets.py で生成
import itemTargetPoolsJson from './item-target-pools.json'
// アイテムごとの入手先の区分。tools/build-item-source-kinds.py で生成
import itemSourceKindsJson from './item-source-kinds.json'
// アイテムごとの入手先の相手（交易商など・祭り）。同じスクリプトで生成
import itemSourceOwnersJson from './item-source-owners.json'
// アイテムごとの、交易商ごとの取引の確率（0〜1）。同じスクリプトで生成
import itemTradeChancesJson from './item-trade-chances.json'

// 対象名 -> リンク先の解決に使う対応表
const GOOD_ID_BY_NAME_JA: Record<string, string> = {}
{
  const jaGoods = (jaJson as { goods: Record<string, string> }).goods
  for (const good of (productionListJson as { goods: any[] }).goods) {
    const nameJa = jaGoods[good.id]
    if (nameJa) GOOD_ID_BY_NAME_JA[nameJa] = good.id
  }
}

const BUILDING_ID_BY_NAME_JA: Record<string, string> = {}
for (const b of (buildingsEffectsJson as { buildings: any[] }).buildings) {
  if (b.nameJa && !(b.nameJa in BUILDING_ID_BY_NAME_JA)) {
    BUILDING_ID_BY_NAME_JA[b.nameJa] = b.id
  }
}

// 「建物効果」に無い建物は、「建物データ」のページを建物名で絞り込んで開く
const SPEC_BUILDING_NAMES = new Set((buildingSpecsJson as { buildings: { name: string }[] }).buildings.map((b) => b.name))

// ページ下部の「対象の総称と内訳」に行がある総称
const POOL_NAMES = new Set((itemTargetPoolsJson as { name: string }[]).map((p) => p.name))

// 表示名(NFC) -> population.md実際の見出しテキスト（括弧付き見出しは括弧まで含める。
// VitePressの見出しslug化がハイフン変換するため、hrefでは`.normalize('NFD')`もかけて
// ビルド後html内のid属性（濁点等がNFD分解された形）と一致させる）
const RESIDENCE_TIER_ANCHOR: Record<string, string> = {
  'リベルトゥス': 'リベルトゥス',
  'プレブス': 'プレブス',
  'エクィテス': 'エクィテス',
  'パトリキ': 'パトリキ',
  'ウェーダー': 'ウェーダー',
  'スミス': 'スミス-ケルト文化路線',
  'アルダー': 'アルダー-ケルト文化路線',
  'メルカトル': 'メルカトル-ローマ文化路線',
  'ノビレス': 'ノビレス-ローマ文化路線',
  '麦打ち人': '麦打ち人',
  '書記': '書記-ギリシャ・ローマ文化路線',
  'ギムナシアリコス': 'ギムナシアリコス-ギリシャ・ローマ文化路線の第3層',
  '陶工': '陶工-クマト-伝統-路線',
  '奉唱巫女': '奉唱巫女-クマト-伝統-路線の第3層',
}

interface TargetLink {
  name: string
  href: string | null
}

function resolveTargetLink(name: string): TargetLink {
  // 「ラティウムの羊牧場」のように地域を付けた表記は、表示はそのままで、建物名でリンク先を探す
  const building = name.replace(/^(ラティウム|アルビオン|アイギュプト)の/, '')
  if (POOL_NAMES.has(name)) {
    return { name, href: `#pool-${name}` }
  } else if (name.endsWith('の生産チェーン')) {
    const goodId = GOOD_ID_BY_NAME_JA[name.slice(0, -'の生産チェーン'.length)]
    if (goodId) return { name, href: `/wiki/production-chains.html#${goodId}` }
  } else if (name.endsWith('の住居')) {
    const tier = name.slice(0, -'の住居'.length)
    const anchor = RESIDENCE_TIER_ANCHOR[tier]
    if (anchor) return { name, href: `/wiki/population.html#${encodeURIComponent(anchor.normalize('NFD'))}` }
  } else if (BUILDING_ID_BY_NAME_JA[building]) {
    return { name, href: `/wiki/buildings.html#${BUILDING_ID_BY_NAME_JA[building]}` }
  } else if (SPEC_BUILDING_NAMES.has(building)) {
    return { name, href: `/wiki/building-specs.html#name=${encodeURIComponent(building)}` }
  }
  return { name, href: null }
}

const RARITY_JA: Record<string, string> = {
  Common: 'コモン',
  Uncommon: 'アンコモン',
  Rare: 'レア',
  Epic: 'エピック',
  Legendary: 'レジェンダリー',
  Mythic: 'ヒロイック',
  Unique: 'ユニーク',
  'Quest Item': 'クエストアイテム',
}

// 表示名は実機（PS5）のアイテム振り直し画面の分野一覧に合わせる（2026-10-26、ユーザー確認）。
// 内部名 Agriculture は「自然」、Diplomacy は「社会」と表示される（一覧9分野に「外交」は無い）。
const NICHE_JA: Record<string, string> = {
  Agriculture: '自然',
  Culture: '文化',
  Diplomacy: '社会',
  Economy: '経済',
  Finance: '財政',
  Military: '軍事',
  Nautics: '航海',
  Religion: '宗教',
  Research: '研究',
}

const REGION_JA: Record<string, string> = {
  latium: 'ラティウム',
  albion: 'アルビオン',
  aegyptus: 'アイギュプト',
}
const REGION_KEYS = Object.keys(REGION_JA)

// 表示用: 3地域とも使えるなら「全地域」、対象から地域が決まらない（船のアイテムなど）なら「指定なし」
function regionLabels(regions: string[]): string[] {
  if (regions.length === 0) return ['指定なし']
  if (regions.length === REGION_KEYS.length) return ['全地域']
  return regions.map((r) => REGION_JA[r])
}

const NICHE_ORDER = ['Economy', 'Agriculture', 'Finance', 'Diplomacy', 'Culture', 'Religion', 'Research', 'Military', 'Nautics']

const RARITY_RANK: Record<string, number> = {
  Mythic: 0,
  Legendary: 1,
  Unique: 2,
  Epic: 3,
  Rare: 4,
  Uncommon: 5,
  Common: 6,
  'Quest Item': 7,
}

const RARITY_EN_FROM_JA: Record<string, string> = Object.fromEntries(
  Object.entries(RARITY_JA).map(([en, ja]) => [ja, en])
)

// カエシリアとの「取引」は黒曜石で払う（実機確認済み、2026-10-17）。元データの価格はコイン換算の
// 値（黒曜石の枚数 x 168。取引43件すべてで一致）なので、割り戻して黒曜石の枚数で表示する。
// 「契約」「撃破ドロップ」など取引以外の取得先は通常のコイン価格のまま。
const OBSIDIAN_RATE = 168
const OBSIDIAN_TRADE_SOURCE = 'カエシリアとの取引'

function toObsidianPrice(price: string, source: string[]): number | null {
  if (!source.some((s) => s.startsWith(OBSIDIAN_TRADE_SOURCE))) return null
  const n = Number(price)
  if (!Number.isInteger(n) || n <= 0 || n % OBSIDIAN_RATE !== 0) return null
  return n / OBSIDIAN_RATE
}

// 入手先の区分（絞り込み用）。tools/build-item-source-kinds.py で生成（取得先の元データの種類から作る）。
// 表示用の取得先の文は、取得先が多い項目の内訳を「多数の交易商・祭りからランダム入手」に畳んでいるので、文から区分を作らない。
// 1つのアイテムが複数の区分に入ることがある。
const SOURCE_KIND_ORDER = [
  '来訪者イベントの報酬',
  '取引',
  '契約',
  '敵の撃破ドロップ',
  'スキルの報酬',
  'クエストの報酬',
  '祭りの報酬',
  '栄誉の殿堂',
]

const FESTIVAL_KIND = '祭りの報酬'

interface ItemEntry {
  guid: string
  nameJa: string
  rarityJa: string
  nicheJa: string
  /** 使える地域（latium / albion / aegyptus）。対象から決まらないものは空 */
  regions: string[]
  /** 表示用。表では1つずつ改行、カードでは「／」でつなぐ */
  regionLabels: string[]
  price: string
  /** 黒曜石で買うアイテムの枚数。コイン価格のときはnull */
  obsidianPrice: number | null
  effects: string[]
  description: string
  targets: string
  targetLinks: TargetLink[]
  /** 対象を建物まで展開した名前。対象名の絞り込み用（表には出さない） */
  targetBuildings: string[]
  caution: string
  boostHint: string
  boostEffects: string[]
  boostCondition: string
  source: string[]
  /** 入手先の区分（絞り込み用。表には出さない） */
  sourceKinds: string[]
  /** 入手先の相手（区分ごと。「取引」→[ウァレリア, ...]）。絞り込み用で、表には出さない */
  sourceOwners: Record<string, string[]>
  /** 取引1回でこのアイテムが出る確率（0〜1）。交易商の名前ごと。取引の相手でない交易商は無い */
  tradeChances: Record<string, number>
  sourceCaution: boolean
  allocation: string
}

export default {
  load(): { items: ItemEntry[]; niches: string[]; rarities: string[]; targets: string[]; regionOptions: { value: string; label: string }[]; pools: { name: string; buildings: string[] }[]; sourceKinds: string[]; sourceOwnerOptions: { group: string; names: string[] }[] } {
    const nicheIndex = Object.fromEntries(NICHE_ORDER.map((n, i) => [n, i]))

    const items: ItemEntry[] = (itemsFull as any[])
      .map((row) => ({
        guid: row.guid,
        nameJa: row.nameJa ?? row.nameEn,
        rarityJa: RARITY_JA[row.rarity] ?? row.rarity,
        nicheJa: NICHE_JA[row.niche] ?? row.niche,
        regions: (itemRegionsJson as Record<string, string[]>)[row.guid] ?? [],
        regionLabels: regionLabels((itemRegionsJson as Record<string, string[]>)[row.guid] ?? []),
        price: row.price ?? '',
        obsidianPrice: toObsidianPrice(row.price ?? '', Array.isArray(row.source) ? row.source : []),
        effects: Array.isArray(row.effects) ? row.effects : [],
        description: row.description ?? '',
        targets: row.targets ?? '',
        targetLinks: (row.targets ? row.targets.split('、') : []).map(resolveTargetLink),
        targetBuildings: (itemTargetBuildingsJson as Record<string, string[]>)[row.guid] ?? [],
        caution: row.caution ?? '',
        boostHint: row.boostHint ?? '',
        boostEffects: Array.isArray(row.boostEffects) ? row.boostEffects : [],
        boostCondition: row.boostCondition ?? '',
        source: Array.isArray(row.source) ? row.source : [],
        sourceKinds: (itemSourceKindsJson as Record<string, string[]>)[row.guid] ?? [],
        sourceOwners: (itemSourceOwnersJson as Record<string, Record<string, string[]>>)[row.guid] ?? {},
        tradeChances: (itemTradeChancesJson as Record<string, Record<string, number>>)[row.guid] ?? {},
        sourceCaution: Boolean(row.sourceCaution),
        allocation: row.allocation ?? '',
        _nicheRank: nicheIndex[row.niche] ?? 99,
        _rarityRank: RARITY_RANK[row.rarity] ?? 99,
      }))
      .sort((a: any, b: any) => {
        if (a._nicheRank !== b._nicheRank) return a._nicheRank - b._nicheRank
        if (a._rarityRank !== b._rarityRank) return a._rarityRank - b._rarityRank
        return a.nameJa.localeCompare(b.nameJa, 'ja')
      })
      .map(({ _nicheRank: _n, _rarityRank: _r, ...item }: any) => item)

    const niches = NICHE_ORDER.map((n) => NICHE_JA[n]).filter((ja) =>
      items.some((i) => i.nicheJa === ja)
    )

    const seenRarities = new Set<string>()
    const rarities: string[] = []
    for (const rank of Object.keys(RARITY_RANK).sort((a, b) => RARITY_RANK[a] - RARITY_RANK[b])) {
      const ja = RARITY_JA[rank]
      if (!seenRarities.has(ja) && items.some((i) => i.rarityJa === ja)) {
        seenRarities.add(ja)
        rarities.push(ja)
      }
    }

    const targetSet = new Set<string>()
    for (const item of items) {
      if (!item.targets) continue
      for (const name of item.targets.split('、')) {
        targetSet.add(name)
      }
    }
    // 総称・生産チェーンの中身の建物名も、候補に出す（「（アイギュプト）」付きは重複するので省く）
    for (const item of items) {
      for (const name of item.targetBuildings) {
        if (!name.endsWith('（アイギュプト）')) targetSet.add(name)
      }
    }
    const targets = Array.from(targetSet).sort((a, b) => a.localeCompare(b, 'ja'))

    const regionOptions = REGION_KEYS.map((value) => ({ value, label: REGION_JA[value] }))

    const pools = [...(itemTargetPoolsJson as { name: string; buildings: string[] }[])].sort((a, b) => a.name.localeCompare(b.name, 'ja'))

    const sourceKinds = SOURCE_KIND_ORDER.filter((k) => items.some((i) => i.sourceKinds.includes(k)))

    // 相手の選択肢: 交易商など（取引・契約・撃破ドロップの相手）と、祭り
    const traderNames = new Set<string>()
    const festivalNames = new Set<string>()
    for (const item of items) {
      for (const [kind, names] of Object.entries(item.sourceOwners)) {
        for (const name of names) (kind === FESTIVAL_KIND ? festivalNames : traderNames).add(name)
      }
    }
    const sourceOwnerOptions = [
      { group: '交易商など', names: [...traderNames].sort((a, b) => a.localeCompare(b, 'ja')) },
      { group: '祭り', names: [...festivalNames].sort((a, b) => a.localeCompare(b, 'ja')) },
    ].filter((g) => g.names.length > 0)

    return { items, niches, rarities, targets, regionOptions, pools, sourceKinds, sourceOwnerOptions }
  },
}
