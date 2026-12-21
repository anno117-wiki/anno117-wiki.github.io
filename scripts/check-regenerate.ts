// 生成スクリプトを流し直して、Git 管理の生成物に差分が出ないかを確かめる（開発PC専用。_local/ の元データが要る）。
// 使い方: bun run check:regenerate [ラベルの一部 ...]   例: bun run check:regenerate アイテム
//   ラベルを省くと、scripts/data-freshness.ts の依存表を上から順に流す。
// 使う場面: 生成スクリプトを直したあと（直す前後で出力が変わらないことの確認）、新しいパッチで元データを取り直したあと。
// 作業ツリーに未コミットの変更があると止まる（流した結果と混ざらないように）。差分が出ても元には戻さない（中身を見て決める）。
import { execSync } from 'child_process';
import { existsSync } from 'fs';
import { resolve } from 'path';
import { dataDependencies } from './data-freshness';

const root = resolve(import.meta.dir, '..');
const git = (args: string): string => execSync(`git ${args}`, { cwd: root, encoding: 'utf8' }).trim();

/** 中身の変わったファイルと新しいファイル。Windows で CRLF で書かれただけのファイルは git status に出るが、中身は同じなので数えない */
function changedFiles(): string {
  try {
    git('update-index -q --refresh');
  } catch {
    // 変わったファイルがあると終了コードが 1 になる。結果は下の diff で見る
  }
  return [git('diff --name-only'), git('diff --cached --name-only'), git('ls-files --others --exclude-standard')]
    .filter((x) => x !== '')
    .join('\n');
}

function main(): number {
  if (!existsSync(resolve(root, '_local/anno-official-data'))) {
    console.error('_local/anno-official-data が無いので流せません（Windows の開発PCで流してください）');
    return 2;
  }
  if (changedFiles() !== '') {
    console.error('作業ツリーに未コミットの変更があります。コミットするか退避してから流してください。');
    return 2;
  }

  const filters = process.argv.slice(2);
  const all = dataDependencies(root);
  const deps = filters.length === 0 ? all : all.filter((d) => filters.some((f) => d.label.includes(f)));
  if (deps.length === 0) {
    console.error(`当てはまる組がありません: ${filters.join(' ')}`);
    return 2;
  }

  const warnings: string[] = [];
  for (const dep of deps) {
    console.log(`== ${dep.label}`);
    for (const command of dep.run) {
      // Windows の Python は既定の文字コードが UTF-8 でないので、-X utf8 を付けて流す（-I があると環境変数 PYTHONUTF8 は効かない）
      const actual = command.replace(/^python /, 'python -X utf8 ');
      console.log(`  $ ${actual}`);
      let output: string;
      try {
        output = execSync(actual, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
      } catch (error) {
        const e = error as { stdout?: string; stderr?: string };
        console.error(`  [NG] 失敗しました: ${actual}\n${e.stderr || e.stdout || String(error)}`);
        return 1;
      }
      // 生成スクリプトの警告（例: 栄誉の殿堂の件数が変わった）を拾う。比率の「警告あり: N件」（サイクルの記載が無い原料の一覧）は前からの知らせなので拾わない
      for (const line of output.split(/\r?\n/)) {
        if (/\[警告\]|WARNING/.test(line)) warnings.push(`${dep.label}: ${line.trim()}`);
      }
    }
  }

  for (const w of warnings) console.warn(`  [WARN] ${w}`);
  const changed = changedFiles();
  if (changed === '') {
    console.log(`OK: ${deps.length}組を流し直して、差分は0件でした`);
    return warnings.length > 0 ? 1 : 0;
  }
  console.error(`[NG] 流し直したら差分が出ました（${changed.split('\n').length}件）:\n${changed}`);
  console.error('中身は git diff で見てください。元に戻すなら git checkout -- . と git clean（新しいファイルがあるとき）を使います。');
  return 1;
}

process.exit(main());
