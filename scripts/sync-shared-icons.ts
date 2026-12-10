import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, statSync } from 'fs';
import { dirname, relative, resolve } from 'path';

// packages/shared/public/icons の画像を、wiki 側 apps/wiki/docs/public/icons/goods にそろえる。
//
// wiki 側の goods フォルダは、Windows の開発PCでは shared の icons へのシンボリックリンクだが、
// Git では別のフォルダとして入っている。Windows で shared にアイコンを足しても wiki 側には入らず、
// Windows 以外（クラウドの Linux 等）でビルドすると docs/icons/goods/ からそのアイコンが消えていた
// （2026-11-25 に61件、2026-12-10 に1件）。build:site の最初にこの同期を行い、置き忘れを防ぐ。
//
// 単体実行: bun run sync:icons

export interface SyncResult {
  skipped: boolean; // 同じ実体（シンボリックリンク）のため何もしなかった
  copied: string[]; // 新しく入れたファイル（dest からの相対パス）
  updated: string[]; // 中身が違っていたので上書きしたファイル
  unchanged: number;
}

function listFiles(dir: string, base = dir, out: string[] = []): string[] {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = resolve(dir, entry.name);
    if (entry.isDirectory()) listFiles(full, base, out);
    else if (entry.isFile()) out.push(relative(base, full).replace(/\\/g, '/'));
  }

  return out;
}

function sameContent(a: string, b: string): boolean {
  if (statSync(a).size !== statSync(b).size) return false;

  return readFileSync(a).equals(readFileSync(b));
}

// src の全ファイルを dest に入れる。無いものは足し、中身が違うものは上書きする。dest にだけあるファイルは消さない。
export function syncDirectory(src: string, dest: string): SyncResult {
  const result: SyncResult = { skipped: false, copied: [], updated: [], unchanged: 0 };
  if (!existsSync(src)) throw new Error(`同期元がありません: ${src}`);

  // Windows ではシンボリックリンクで同じ実体になっている。自分自身へのコピーで壊さないよう、何もしない
  if (existsSync(dest) && realpathSync(src) === realpathSync(dest)) {
    result.skipped = true;

    return result;
  }

  for (const file of listFiles(src)) {
    const from = resolve(src, file);
    const to = resolve(dest, file);
    if (!existsSync(to)) {
      mkdirSync(dirname(to), { recursive: true });
      copyFileSync(from, to);
      result.copied.push(file);
    } else if (!sameContent(from, to)) {
      copyFileSync(from, to);
      result.updated.push(file);
    } else {
      result.unchanged++;
    }
  }

  return result;
}

export function syncSharedIcons(root: string): SyncResult {
  return syncDirectory(resolve(root, 'packages/shared/public/icons'), resolve(root, 'apps/wiki/docs/public/icons/goods'));
}

export function reportSync(result: SyncResult): void {
  if (result.skipped) {
    console.log('  OK: wiki 側の goods フォルダは shared の icons と同じ実体（シンボリックリンク）。同期は不要');

    return;
  }
  const changed = result.copied.length + result.updated.length;
  if (changed === 0) {
    console.log(`  OK: shared のアイコン ${result.unchanged}件は、wiki 側にそろっています`);

    return;
  }
  console.log(`  同期: 新しく ${result.copied.length}件・上書き ${result.updated.length}件を wiki 側の goods フォルダに入れました`);
  for (const file of [...result.copied, ...result.updated].slice(0, 10)) console.log(`    - ${file}`);
  if (changed > 10) console.log(`    （ほか ${changed - 10}件）`);
  console.log('    ※ 新しく入れたファイルは .gitignore の対象なのでコミットは要りません（ビルドのたびにそろえます）');
}

if (import.meta.main) {
  try {
    const root = resolve(import.meta.dir, '..');
    console.log('Syncing shared icons -> wiki goods ...');
    reportSync(syncSharedIcons(root));
  } catch (error) {
    console.error(`  [ERROR] アイコンの同期に失敗しました: ${String(error)}`);
    process.exit(1);
  }
}
