import { test, expect, type Page } from '@playwright/test';

/**
 * wiki の一覧ページ: 下までスクロールして絞り込んでも、結果が画面の外に出ない
 *
 * 一覧が縮んでページが短くなってもスクロール位置が残り、画面にページ下部が映る問題の再発防止。
 * 一覧の先頭が絞り込み欄の下に見えていることを確かめる（keepListInView.ts）。
 * wiki の開発サーバー（5201）は playwright.config.ts の webServer が起動する。
 */
const WIKI = 'http://localhost:5201';

interface ListPage {
  name: string;
  path: string;
  /** 絞り込み欄（FilterBar） */
  bar: string;
  /** 一覧の先頭の要素。表とカードのように片方が非表示になる組は、カンマでつなぐ */
  list: string;
  /** 検索語。1件以上に絞れるもの */
  query: string;
}

const LIST_PAGES: ListPage[] = [
  { name: 'アイテム一覧', path: '/wiki/items.html', bar: '.item-filters', list: '.items-table-wrap, .items-card-list', query: '説教' },
  { name: '建物効果', path: '/wiki/buildings.html', bar: '.buildings-filter-bar', list: '.buildings-table-wrap, .bt-cards', query: '製材所' },
  { name: '建物データ', path: '/wiki/building-specs.html', bar: '.bs-filters', list: '.bs-table-wrap, .bs-cards', query: '製材所' },
  { name: '称賛', path: '/wiki/praise.html', bar: '.pr-filter', list: '.pr-set', query: '施しの川' },
  { name: 'クエスト', path: '/wiki/quests.html', bar: '.ql-filters', list: '.ql-quest', query: 'アイギュプト人部隊' },
];

const VIEWPORTS = [
  { label: 'PC', use: { viewport: { width: 1280, height: 800 } } },
  { label: 'スマホ', use: { viewport: { width: 390, height: 664 }, hasTouch: true, isMobile: true } },
];

async function openList(page: Page, p: ListPage) {
  await page.goto(WIKI + p.path, { waitUntil: 'domcontentloaded', timeout: 90_000 });
  await page.waitForSelector(`${p.bar} input`, { timeout: 90_000 });
  // 一覧の描画（表示するまでに時間がかかる一覧がある）を待つ
  await page.waitForSelector(p.list, { state: 'attached', timeout: 90_000 });
  await page.waitForTimeout(500);
}

/** 表示中の一覧の先頭の上端と、絞り込み欄の下端（画面上の位置） */
async function measure(page: Page, p: ListPage) {
  return page.evaluate(({ bar, list }) => {
    const first = [...document.querySelectorAll<HTMLElement>(list)].find((el) => el.offsetParent !== null);
    return {
      scrollY: Math.round(window.scrollY),
      viewportHeight: window.innerHeight,
      barBottom: Math.round(document.querySelector(bar)!.getBoundingClientRect().bottom),
      listTop: first ? Math.round(first.getBoundingClientRect().top) : null,
    };
  }, { bar: p.bar, list: p.list });
}

for (const vp of VIEWPORTS) {
  test.describe(`一覧の絞り込みとスクロール（${vp.label}）`, () => {
    test.use(vp.use);
    test.setTimeout(180_000);

    for (const p of LIST_PAGES) {
      test(`${p.name}: 下までスクロールして検索しても、結果が欄の下に見える`, async ({ page }) => {
        await openList(page, p);
        await page.evaluate(() => window.scrollTo(0, 3000));
        await page.waitForTimeout(300);
        expect((await measure(page, p)).scrollY).toBeGreaterThan(1000);

        await page.locator(`${p.bar} input`).first().click();
        await page.locator(`${p.bar} input`).first().pressSequentially(p.query, { delay: 60 });
        await page.waitForTimeout(600);

        const m = await measure(page, p);
        expect(m.listTop, '一覧の先頭が見つかる').not.toBeNull();
        // 先頭が絞り込み欄に隠れず、画面の中にある（欄の下端から数px下に置く）
        expect(m.listTop!).toBeGreaterThanOrEqual(m.barBottom);
        expect(m.listTop!).toBeLessThan(m.viewportHeight);
      });

      test(`${p.name}: 一番上で検索したときは、スクロール位置を動かさない`, async ({ page }) => {
        await openList(page, p);
        // 入力欄が画面の下端にあるスマホでは、クリックしたときにブラウザが欄を画面に入れる分だけ動く。
        // それは今回の処理ではないので、クリック後の位置を基準にして、入力しても動かないことを見る
        await page.locator(`${p.bar} input`).first().click();
        await page.waitForTimeout(300);
        const before = (await measure(page, p)).scrollY;
        await page.locator(`${p.bar} input`).first().pressSequentially(p.query, { delay: 60 });
        await page.waitForTimeout(600);
        expect((await measure(page, p)).scrollY).toBe(before);
      });
    }

    test('称賛: 下までスクロールして0件になっても、空の案内が欄の下に見える', async ({ page }) => {
      const p = LIST_PAGES.find((x) => x.name === '称賛')!;
      await openList(page, p);
      await page.evaluate(() => window.scrollTo(0, 3000));
      await page.waitForTimeout(300);
      await page.locator(`${p.bar} input`).first().click();
      await page.locator(`${p.bar} input`).first().pressSequentially('存在しない語zzz', { delay: 40 });
      const empty = page.locator('.pr-empty');
      await expect(empty).toBeVisible();
      await page.waitForTimeout(400);
      const box = await empty.boundingBox();
      const barBottom = (await measure(page, p)).barBottom;
      expect(box!.y).toBeGreaterThanOrEqual(barBottom);
      expect(box!.y).toBeLessThan(page.viewportSize()!.height);
    });
  });
}
