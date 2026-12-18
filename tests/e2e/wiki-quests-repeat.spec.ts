import { test, expect } from '@playwright/test';

/**
 * wiki のクエスト一覧: 連続して全く同じ内容の目標は、1つにまとめて「×N」と出す（QuestList.vue）
 */
const URL = 'http://localhost:5201/wiki/quests.html';

const VIEWPORTS = [
  { label: 'PC', use: { viewport: { width: 1280, height: 800 } } },
  { label: 'スマホ', use: { viewport: { width: 390, height: 664 }, hasTouch: true, isMobile: true } },
];

for (const vp of VIEWPORTS) {
  test.describe(`クエスト一覧の同じ目標のまとめ（${vp.label}）`, () => {
    test.use(vp.use);
    test.setTimeout(180_000);

    test('「怪しい珍味」の同じ目標4つが「×4」で1つに出る', async ({ page }) => {
      await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 90_000 });
      await page.waitForSelector('.ql-filters input', { timeout: 90_000 });
      await page.waitForSelector('.ql-quest', { state: 'attached', timeout: 90_000 });

      await page.locator('.ql-filters input[type="search"], .ql-filters input[type="text"]').first().fill('怪しい珍味');
      const quest = page.locator('.ql-quest').first();
      await quest.locator('summary').click();

      await expect(quest.locator('.ql-count')).toHaveText('×4', { timeout: 10_000 });
      // 同じ文の目標が並んでいないこと（まとめた1つだけ）
      await expect(quest.locator('.ql-step-head', { hasText: '指定の場所まで航海する' })).toHaveCount(1);

      const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(over).toBeLessThanOrEqual(0);
    });
  });
}
