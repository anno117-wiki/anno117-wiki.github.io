import { build, mergeConfig, loadConfigFromFile } from 'vite';
import { execSync } from 'child_process';
import { rmSync, mkdirSync, cpSync, writeFileSync, existsSync, statSync, readdirSync } from 'fs';
import { resolve, pathToFileURL } from 'path';
import { checkSite, reportSiteCheck } from './check-site';
import { syncSharedIcons, reportSync } from './sync-shared-icons';

const root = resolve(import.meta.dir, '..');
const docsDir = resolve(root, 'docs');
const wikiDist = resolve(root, 'apps/wiki/docs/.vitepress/dist');

// Step 0: 一次データ(_local/anno-official-data)より生成物が古くないか確認する（警告のみ、ビルドは止めない）。
// build-buildings-data.py / build-items-ja.py 等の生成スクリプトが一次ソース更新後に
// 再実行されないまま放置される事故（DLC02データが手編集のみで一次ソースに未反映等）を検知する。
console.log('[0/5] Checking generated data freshness...');
checkDataFreshness();

function checkDataFreshness(): void {
  // 生産チェーンの木（tools/build-chain-ratios.py が読むもの）。list.json・item-compatibility.json・アイギュプト分は読まれない
  const productionsDir = resolve(root, 'packages/shared/public/productions');
  const chainTrees = existsSync(productionsDir)
    ? readdirSync(productionsDir)
        .filter((f) => f.endsWith('.json') && f !== 'list.json' && f !== 'item-compatibility.json' && !f.startsWith('aegyptus_'))
        .map((f) => resolve(productionsDir, f))
    : [];
  const pairs: Array<{ label: string; sources: string[]; outputs: string[] }> = [
    {
      label: '建物データ（tools/build-buildings-data.py）',
      sources: [
        resolve(root, '_local/anno-official-data/config/export/assets.xml'),
        resolve(root, '_local/anno-official-data/official_master.csv'),
      ],
      outputs: [resolve(root, 'apps/wiki/docs/wiki/buildings-effects.json')],
    },
    {
      label: 'アイテムデータ（tools/build-items-ja.py, tools/build-calculator-items.py）',
      sources: [resolve(root, '_local/anno-official-data/v2.0.0.1/items_export_with_effects.csv')],
      outputs: [
        resolve(root, 'packages/shared/public/data/items-full.json'),
        resolve(root, 'packages/shared/public/productions/item-compatibility.json'),
      ],
    },
    {
      // apply-skilltree-connections.pyはtech["connections"]/annoS/annoRを無条件上書きするため、
      // 一次ソース更新後に再実行すると、DLC02手編集分の接続情報が古い値で潰される恐れがある。
      label: 'スキルツリー接続データ（tools/apply-skilltree-connections.py）',
      sources: [resolve(root, '_local/skilltree-full-data.json')],
      outputs: [resolve(root, 'apps/wiki/docs/wiki/techs.json')],
    },
    {
      // 生産チェーンを直したのに比率を作り直さないと、増えた原料（例: ラウンジャーの亜麻畑）の数が表示から抜ける（2026-12-21 に発覚）
      label: '生産チェーンの比率（tools/build-chain-ratios.py）',
      sources: chainTrees,
      outputs: [resolve(root, 'apps/wiki/docs/wiki/chain-ratios.json')],
    },
  ];

  for (const { label, sources, outputs } of pairs) {
    const sourceMtimes = sources.filter(existsSync).map((p) => statSync(p).mtimeMs);
    const outputMtimes = outputs.filter(existsSync).map((p) => statSync(p).mtimeMs);
    if (sourceMtimes.length === 0 || outputMtimes.length === 0) continue;
    const newestSource = Math.max(...sourceMtimes);
    const oldestOutput = Math.min(...outputMtimes);
    if (newestSource > oldestOutput) {
      console.warn(`  [WARN] ${label}: 一次ソースが生成物より新しいです。再生成スクリプトの実行を検討してください。`);
    }
  }
}

// Step 0b: shared のアイコンを wiki 側の goods フォルダにそろえる（Windows 以外で、足したアイコンが docs/ から消えるのを防ぐ。警告のみ、ビルドは止めない）
console.log('[0/5] Syncing shared icons to wiki goods folder...');
try {
  reportSync(syncSharedIcons(root));
} catch (error) {
  console.warn(`  [WARN] アイコンの同期に失敗しました。docs/ からアイコンが消えていないか、最後の検査で確かめてください: ${String(error)}`);
}

// Step 1: docs/ をクリーン
console.log('[1/5] Cleaning docs/...');
if (existsSync(docsDir)) rmSync(docsDir, { recursive: true, force: true });
mkdirSync(docsDir, { recursive: true });

// Step 2: calculator → docs/calculator/
console.log('[2/5] Building calculator (base=/calculator/)...');
const configResult = await loadConfigFromFile(
  { command: 'build', mode: 'production' },
  resolve(root, 'vite.config.ts'),
  root
);
const calculatorConfig = mergeConfig(configResult!.config, {
  base: '/calculator/',
  build: {
    outDir: resolve(root, 'docs/calculator'),
    emptyOutDir: true,
  },
});
await build(calculatorConfig);

// Step 3: wiki → apps/wiki/docs/.vitepress/dist → docs/
console.log('[3/5] Building wiki...');
execSync('bun run build', { cwd: resolve(root, 'apps/wiki'), stdio: 'inherit' });
cpSync(wikiDist, docsDir, { recursive: true });

// Step 4: .nojekyll
console.log('[4/5] Placing .nojekyll...');
writeFileSync(resolve(docsDir, '.nojekyll'), '');

// Step 5: 生成物の検査（必須ファイル・sitemap・サイト内リンク）。問題があればビルド失敗として終える。
console.log('[5/5] Checking docs/ ...');
if (!reportSiteCheck(checkSite(docsDir))) process.exit(1);

console.log('Done. docs/ = wiki(/) + calculator(/calculator/)');
