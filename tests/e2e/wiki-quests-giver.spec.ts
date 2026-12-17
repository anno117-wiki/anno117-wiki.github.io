import { test, expect } from '@playwright/test';

/**
 * wiki のクエスト一覧: 「依頼人」で絞り込める（QuestList.vue）
 * wiki の開発サーバー（5201）は playwright.config.ts の webServer が起動する。
 */
const URL = 'http://localhost:5201/wiki/quests.html';
const GIVER = 'ベン・バーリオン';

const VIEWPORTS = [
  { label: 'PC', use: { viewport: { width: 1280, height: 800 } }, needsOpen: false },
  { label: 'スマホ', use: { viewport: { width: 390, height: 664 }, hasTouch: true, isMobile: true }, needsOpen: true },
];

for (const vp of VIEWPORTS) {
  test.describe(`クエスト一覧の依頼人の絞り込み（${vp.label}）`, () => {
    test.use(vp.use);
    test.setTimeout(180_000);

    test('依頼人を選ぶとその依頼人のクエストだけに絞られ、リセットで戻る', async ({ page }) => {
      await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 90_000 });
      await page.waitForSelector('.ql-filters input', { timeout: 90_000 });
      await page.waitForSelector('.ql-quest', { state: 'attached', timeout: 90_000 });

      const count = page.locator('.ql-filters .filter-bar-count');
      const all = Number((await count.innerText()).replace(/\D/g, ''));
      expect(all).toBeGreaterThan(100);

      // スマホでは、名前の検索欄以外は［絞り込み］を開くと出る
      if (vp.needsOpen) await page.locator('.ql-filters .filter-bar-toggle').click();

      const select = page.locator('.ql-filters select', { has: page.locator(`option[value="${GIVER}"]`) });
      await select.selectOption(GIVER);

      const narrowed = Number((await count.innerText()).replace(/\D/g, ''));
      expect(narrowed).toBeGreaterThan(0);
      expect(narrowed).toBeLessThan(all);
      // 出ているクエストは、すべてその依頼人（各クエストの「依頼人: ○○」の札）
      const tags = await page.locator('.ql-quest:visible .ql-tag', { hasText: '依頼人:' }).allInnerTexts();
      expect(tags.length).toBe(narrowed);
      for (const t of tags) expect(t).toContain(GIVER);

      await page.locator('.ql-reset').click();
      expect(Number((await count.innerText()).replace(/\D/g, ''))).toBe(all);
    });
  });
}
