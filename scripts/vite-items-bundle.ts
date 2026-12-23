import { readdirSync, readFileSync } from 'fs';
import { resolve } from 'path';
import type { Plugin } from 'vite';

/**
 * 計算機が起動時に読むアイテム（data/items/{guid}.json）を、1ファイル data/items-bundle.json にまとめる。
 * 1件ずつ読むと通信が100回を超えるため。元の個別ファイルは、そのまま公開物に残る。
 * 中身は { "<guid>": 個別ファイルの内容 }。ビルド時は公開物に書き出し、開発サーバーでは要求のたびに作る。
 */
const BUNDLE_PATH = 'data/items-bundle.json';

function createBundle(itemsDir: string): string {
  const bundle: Record<string, unknown> = {};
  for (const name of readdirSync(itemsDir).filter((n) => n.endsWith('.json')).sort()) {
    try {
      bundle[name.slice(0, -'.json'.length)] = JSON.parse(readFileSync(resolve(itemsDir, name), 'utf-8'));
    } catch (error) {
      throw new Error(`アイテムのJSONを読めません: ${name}: ${String(error)}`);
    }
  }
  return JSON.stringify(bundle);
}

export function itemsBundle(itemsDir: string): Plugin {
  return {
    name: 'anno-items-bundle',
    generateBundle() {
      this.emitFile({ type: 'asset', fileName: BUNDLE_PATH, source: createBundle(itemsDir) });
    },
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        if (!req.url?.split('?')[0].endsWith(`/${BUNDLE_PATH}`)) return next();
        try {
          const body = createBundle(itemsDir);
          res.setHeader('Content-Type', 'application/json');
          res.end(body);
        } catch (error) {
          next(error);
        }
      });
    },
  };
}
