import { build, mergeConfig, loadConfigFromFile } from 'vite';
import { execSync } from 'child_process';
import { rmSync, mkdirSync, cpSync, writeFileSync, existsSync } from 'fs';
import { resolve } from 'path';
import { findStaleData, reportStaleData } from './data-freshness';
import { checkSite, reportSiteCheck } from './check-site';
import { syncSharedIcons, reportSync } from './sync-shared-icons';

const root = resolve(import.meta.dir, '..');
const docsDir = resolve(root, 'docs');
const wikiDist = resolve(root, 'apps/wiki/docs/.vitepress/dist');

// Step 0: 元データより生成物が古くないか確認する（警告のみ、ビルドは止めない）。
// 生成スクリプトの流し忘れ（例: チェーンを直して比率を作り直さない）を見つける。依存表は scripts/data-freshness.ts
console.log('[0/5] Checking generated data freshness...');
try {
  reportStaleData(findStaleData(root));
} catch (error) {
  console.warn(`  [WARN] 生成データの鮮度を確かめられませんでした: ${String(error)}`);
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
