import { test, expect } from '@playwright/test';

/**
 * wiki のクエスト一覧: 効果の札の隣に、効果の中身（例: パトリキの住居: 幸福度 +2（4時間））が出る（QuestList.vue）
 * wiki の開発サーバー（5201）は playwright.config.ts の webServer が起動する。
 */
const URL = 'http://localhost:5201/wiki/quests.html';

const VIEWPORTS = [
  { label: 'PC', use: { viewport: { width: 1280, height: 800 } } },
  { label: 'スマホ', use: { viewport: { width: 390, height: 664 }, hasTouch: true, isMobile: true } },
];

for (const vp of VIEWPORTS) {
  test.describe(`クエスト一覧の効果の中身（${vp.label}）`, () => {
    test.use(vp.use);
    test.setTimeout(180_000);

    test('効果の札の隣に中身が出て、横にはみ出さない', async ({ page }) => {
      await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 90_000 });
      await page.waitForSelector('.ql-filters input', { timeout: 90_000 });
      await page.waitForSelector('.ql-quest', { state: 'attached', timeout: 90_000 });

      await page.locator('.ql-filters input[type="search"], .ql-filters input[type="text"]').first().fill('謎のムルミロ戦士');
      const quest = page.locator('.ql-quest').first();
      await quest.locator('summary').click();

      const detail = quest.locator('.ql-reward-detail').first();
      await expect(detail).toBeVisible({ timeout: 10_000 });
      await expect(detail).toContainText('幸福度');
      await expect(detail).toContainText('時間');

      const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(over).toBeLessThanOrEqual(0);
    });
  });
}
