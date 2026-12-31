// 生成データの依存表と鮮度の確認（build:site の [0/5]。警告のみで、ビルドは止めない）。
// 「元データを変えたら、どの生成スクリプトをどの順に流すか」の正本はこの表。
// 生成スクリプトの入出力を変えたら、この表と docs-notes/site-structure-map.md の4節を一緒に直す。
// 元データ（_local/）が無い環境（クラウド）では、その組は飛ばす。
import { existsSync, readdirSync, statSync } from 'fs';
import { resolve } from 'path';

export interface DataDependency {
  /** 何のデータか */
  label: string;
  /** 流す順のコマンド。警告に出す */
  run: string[];
  /** 読む元データ（どれか1つでも生成物より新しければ警告） */
  sources: string[];
  /** 生成物（最も古いものと比べる） */
  outputs: string[];
  /** 流す前に気をつけること */
  note?: string;
}

const OFFICIAL = '_local/anno-official-data';
const WIKI_DATA = 'apps/wiki/docs/wiki';
const ITEMS_FULL = 'packages/shared/public/data/items-full.json';

/** dir 直下の .json のうち、除外名と接頭辞に当たらないもの（root からの相対パス） */
function listJson(root: string, dir: string, exclude: string[] = [], excludePrefix?: string): string[] {
  const abs = resolve(root, dir);
  if (!existsSync(abs)) return [];
  return readdirSync(abs)
    .filter((f) => f.endsWith('.json') && !exclude.includes(f) && !(excludePrefix && f.startsWith(excludePrefix)))
    .map((f) => `${dir}/${f}`);
}

/** 依存表（root からの相対パス）。上流から下流の順に並べる */
export function dataDependencies(root: string): DataDependency[] {
  // 生産チェーンの木（build-chain-ratios.py が読むもの）。list.json・item-compatibility.json・アイギュプト分は読まれない
  const chainTrees = listJson(root, 'packages/shared/public/productions', ['list.json', 'item-compatibility.json'], 'aegyptus_');
  return [
    {
      label: '建物効果',
      run: [
        'python tools/build-buildings-data.py',
        'python tools/apply-buildings-v301.py',
        'python tools/build-buildings-aegyptus.py',
        'python tools/apply-demand-tier.py',
      ],
      sources: [`${OFFICIAL}/v2.1/assets.xml`, `${OFFICIAL}/official_master.csv`],
      outputs: [`${WIKI_DATA}/buildings-effects.json`],
      // 住民層(tier)はアイコンから決まる。アイコンを直したら apply-demand-tier.py まで流す（2026-12-18 にアイコンだけ直して、層が古いまま残った）
      note: '元データに無い分（DLC02・skillBonuses など）は、スクリプトが既存の JSON から引き継ぐ。流す前後で差分を確かめる',
    },
    {
      // 足りない絵だけを作る（あるものは作り直さない）。生成物の日付では古さを測れないので、outputs は空
      label: 'アイギュプトの建物アイコン',
      run: ['python -I tools/build-aegyptus-building-icons.py'],
      sources: [`${WIKI_DATA}/buildings-aegyptus.json`],
      outputs: [],
    },
    {
      label: '建物データ（サイズ・範囲）',
      run: ['python tools/build-building-specs.py'],
      sources: [`${OFFICIAL}/v3.0.1-steam/assets.xml`, `${OFFICIAL}/official_master.csv`],
      outputs: [`${WIKI_DATA}/building-specs-list.json`],
    },
    {
      label: 'クエスト一覧',
      run: ['python tools/build-quests-data.py', 'python tools/normalize-item-quest-sources.py'],
      sources: [
        `${OFFICIAL}/v3.0.2-annohead/anno.sqlite`,
        `${OFFICIAL}/v3.0.1-planner/quests.json`,
        'tools/data/quests-ja-overrides.json',
      ],
      outputs: [`${WIKI_DATA}/quests-list.json`],
    },
    {
      // apply-items-v3.py はクエスト一覧も読む（クエストの取得先の行）
      label: 'アイテム一覧',
      // build-items-ja.py が 2.1 の479件の土台を作り、apply-items-v3.py が 3.0.2 に合わせる（2026-12-21 に土台から流して差分0件）
      run: ['python -I tools/build-items-ja.py', 'python -I tools/apply-items-v3.py', 'python tools/normalize-item-quest-sources.py'],
      sources: [`${OFFICIAL}/v2.1/items_export_with_effects.csv`, `${OFFICIAL}/v3.0.2-steam/assets.xml`, `${WIKI_DATA}/quests-list.json`],
      outputs: [ITEMS_FULL],
    },
    {
      label: 'アイテムの入手先の区分',
      run: ['python tools/build-item-source-kinds.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`, ITEMS_FULL],
      outputs: [
        `${WIKI_DATA}/item-source-kinds.json`,
        `${WIKI_DATA}/item-source-owners.json`,
        `${WIKI_DATA}/item-trade-chances.json`,
      ],
    },
    {
      label: 'アイテムの対象の建物',
      run: ['python tools/build-item-targets.py'],
      sources: [ITEMS_FULL],
      outputs: [`${WIKI_DATA}/item-target-buildings.json`, `${WIKI_DATA}/item-target-pools.json`],
    },
    {
      label: 'アイテムの地域',
      run: ['python tools/build-item-regions.py'],
      sources: [ITEMS_FULL],
      outputs: [`${WIKI_DATA}/item-regions.json`],
    },
    {
      // build-calc-aegyptus.py は regions-aegyptus.json を読むので、この順に流す。list.json・ja.json・en.json も書き換える
      label: 'アイギュプトの生産チェーン（地域別商品・計算機）',
      run: ['python -I tools/build-regions-aegyptus.py', 'python -I tools/build-calc-aegyptus.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [
        `${WIKI_DATA}/regions-aegyptus.json`,
        `${WIKI_DATA}/chain-ratios-aegyptus.json`,
        ...listJson(root, 'packages/shared/public/productions').filter((p) => p.split('/').pop()!.startsWith('aegyptus_')),
      ],
    },
    {
      // 効く商品はチェーンの name で決まるので、チェーン（アイギュプト分も）を直したら流す（2026-12-21 に蜂の巣の名前の変更を流し漏らした）
      label: '計算機の専門家アイテム',
      run: ['python tools/build-calculator-items.py'],
      sources: [ITEMS_FULL, ...listJson(root, 'packages/shared/public/productions', ['list.json', 'item-compatibility.json'])],
      outputs: listJson(root, 'packages/shared/public/data/items'),
      note: '翻訳ファイル ja.json・en.json も書き換えるので、流したら差分を見てコミットする',
    },
    {
      // build-techs-dlc03.py が DLC03 の項目を、apply-tech-repeatable.py が繰り返しスキルを入れる。
      // apply-skilltree-connections.py は connections/annoS/annoR を元データで上書きする。実機で足した接続はスクリプトの MANUAL_EDGES
      label: 'スキルツリー',
      run: ['python -I tools/build-techs-dlc03.py', 'python -I tools/apply-tech-repeatable.py', 'python tools/apply-skilltree-connections.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`, '_local/skilltree-full-data.json'],
      outputs: [`${WIKI_DATA}/techs.json`],
      note: '先に _local/skilltree-full-data.json が最新のDLCに合っているか確かめる',
    },
    {
      // 絵の元（DDS）は 3.0.1 のときに展開したもの。足りなければスクリプトが一覧を出して止まる
      label: '研究のアイコン',
      run: ['python -I tools/build-tech-icons.py'],
      sources: [`${WIKI_DATA}/techs.json`, `${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/tech-icons.json`],
    },
    {
      label: 'DLC03のスキルが建物に付ける効果',
      run: ['python -I tools/build-skill-bonuses-dlc03.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/skill-bonuses-dlc03.json`],
    },
    {
      // 生産チェーンを直したのに比率を作り直さないと、増えた原料（例: ラウンジャーの亜麻畑）の数が表示から抜ける（2026-12-21 に発覚）
      label: '生産チェーンの比率',
      run: ['python tools/build-chain-ratios.py'],
      sources: chainTrees,
      outputs: [`${WIKI_DATA}/chain-ratios.json`],
    },
    {
      label: '船データ',
      run: ['python tools/build-ships-data.py'],
      sources: [`${OFFICIAL}/v3.0.1-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/ships-list.json`],
    },
    {
      // 流すのは DLC03 の更新だけ。土台を作った build-patrons-data.py（v2.1）から流すと、トトの説明文が今と変わる（2026-12-21 に確認）
      label: '信仰神',
      run: ['python -I tools/build-patrons-dlc03.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/patrons.json`],
    },
    {
      label: '輝き',
      run: ['python -I tools/build-splendor-data.py'],
      sources: [`${OFFICIAL}/v2.1/assets.xml`],
      outputs: [`${WIKI_DATA}/splendor.json`],
      note: '手で書いた文はスクリプトの SPECIALS。JSON を直に直さない',
    },
    {
      // 1〜40段階とアイギュプトは 3.0 の元データ、41〜45段階は v2.1 の元データ
      label: '街の状況',
      run: ['python -I tools/build-city-status-data.py', 'python -I tools/build-city-status-data-v3.py'],
      sources: [`${OFFICIAL}/v2.1/assets.xml`, `${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/city-status.json`],
    },
    {
      label: '商品需要逆引き',
      run: ['python -I tools/build-needs-index.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/needs-index.json`],
    },
    {
      label: '住居の軒数（生産建物1棟で何軒ぶん）',
      run: ['python -I tools/build-residence-supply.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`, 'packages/shared/public/productions/list.json'],
      outputs: [`${WIKI_DATA}/residence-supply.json`],
    },
    {
      label: 'アイギュプトの住民層の需要',
      run: ['python -I tools/build-aegyptus-needs.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/population-aegyptus.json`],
    },
    {
      label: 'アイギュプトの生産チェーン一覧',
      run: ['python -I tools/build-chain-aegyptus.py'],
      sources: [`${OFFICIAL}/v3.0.2-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/production-chains-aegyptus.json`],
    },
    {
      label: '商品の生産者',
      run: ['python -I tools/build-goods-producers.py'],
      sources: [`${OFFICIAL}/buildings-data.json`],
      outputs: [`${WIKI_DATA}/goods-producers.json`],
    },
    {
      // アイコンの縮小版。あるものは作り直さないので、outputs は空
      label: 'アイコンの縮小版',
      run: ['python -I tools/build-icon-thumbs.py'],
      sources: [],
      outputs: [],
    },
    {
      label: '称賛一覧',
      run: ['python tools/build-praise-data.py'],
      sources: [`${OFFICIAL}/v3.0.1-steam/assets.xml`],
      outputs: [`${WIKI_DATA}/praise-list.json`],
    },
  ];
}

/** 元データが生成物より新しい組を返す */
export function findStaleData(root: string, deps: DataDependency[] = dataDependencies(root)): DataDependency[] {
  const mtime = (p: string): number | undefined => {
    const abs = resolve(root, p);
    return existsSync(abs) ? statSync(abs).mtimeMs : undefined;
  };
  return deps.filter(({ sources, outputs }) => {
    const sourceTimes = sources.map(mtime).filter((t): t is number => t !== undefined);
    const outputTimes = outputs.map(mtime).filter((t): t is number => t !== undefined);
    if (sourceTimes.length === 0 || outputTimes.length === 0) return false;
    return Math.max(...sourceTimes) > Math.min(...outputTimes);
  });
}

export function reportStaleData(stale: DataDependency[]): void {
  for (const { label, run, note } of stale) {
    console.warn(`  [WARN] ${label}: 元データが生成物より新しいです。次の順に流すか検討してください: ${run.join(' -> ')}`);
    if (note) console.warn(`         注意: ${note}`);
  }
}

// 単体で流したとき（bun scripts/data-freshness.ts）は、表の全件と結果を出す
if (import.meta.main) {
  const root = resolve(import.meta.dir, '..');
  const deps = dataDependencies(root);
  const stale = findStaleData(root, deps);
  for (const dep of deps) {
    const mark = stale.includes(dep) ? 'WARN' : 'OK  ';
    console.log(`[${mark}] ${dep.label}: ${dep.run.join(' -> ')}`);
  }
  reportStaleData(stale);
}
