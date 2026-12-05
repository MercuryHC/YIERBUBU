import { expect, test, type Page } from '@playwright/test';

async function state(page: Page, value: string) {
  await page.evaluate(value => { (window as any).testState = value; }, value);
  if (value !== 'idle') await expect(page.locator('.ai-status')).toHaveAttribute('data-state', value);
}
async function canvas(page: Page) {
  return page.locator('canvas').evaluate((element: HTMLCanvasElement) => element.toDataURL());
}
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    const listeners: Record<string, (event: any) => void> = {};
    const preferences = { character: '一二', scale: 100, opacity: 100, alwaysOnTop: true,
      keyProjection: false, devicesFacePet: false, aiCompanion: true };
    Object.assign(window, { testState: 'idle', testListeners: listeners, testPreferences: preferences,
      __TAURI__: {
        window: { getCurrentWindow: () => ({ startDragging: async () => {}, listen: async (name: string, fn: any) => {
          listeners[name] = fn; return () => { delete listeners[name]; };
        } }) },
        core: { invoke: async (command: string) => {
          if (command === 'get_pet_settings') return { preferences, inputEnabled: true, autostart: false };
          if (command === 'get_ai_status') return { listening: true, error: null,
            snapshot: { state: (window as any).testState, activeSessions: 1 } };
        } },
      },
    });
  });
  await page.goto('/');
});

test('AI animates with no keyboard input, waits, then restores real keyboard control', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await state(page, 'working');
  await expect(page.locator('.ai-status')).toHaveText('Codex 正在使用工具');
  await page.waitForTimeout(1700); // finish entrance/idle transitions
  const first = await canvas(page);
  await page.waitForTimeout(130);
  expect(await canvas(page)).not.toBe(first);
  await state(page, 'waiting');
  await page.waitForTimeout(400);
  const waiting = await canvas(page);
  await page.waitForTimeout(200);
  expect(await canvas(page)).toBe(waiting);
  await state(page, 'stopped');
  await expect(page.locator('.ai-status')).toHaveText('Codex 已停止响应');
  await state(page, 'error');
  await expect(page.locator('.ai-status')).toHaveText('Codex AI 执行遇到异常');
  await state(page, 'working');
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.aiCompanion = false;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  await expect(page.locator('.ai-status')).toBeHidden();
  await page.keyboard.down('f');
  await expect(page.locator('#press-status')).toContainText('按下');
  await page.keyboard.up('f');
  await expect(page.locator('#press-status')).toContainText('松开');
  expect(errors).toEqual([]);
});

test('reduced motion keeps a static working pose', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await state(page, 'working');
  await page.waitForTimeout(300);
  const first = await canvas(page);
  await page.waitForTimeout(200);
  expect(await canvas(page)).toBe(first);
  await expect(page.locator('.ai-status')).toBeVisible();
});

test('AI wakes an idle pet and follows the alternate character and keyboard direction', async ({ page }) => {
  await page.clock.install();
  await page.clock.fastForward(130_000);
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.character = '布布';
    w.testPreferences.devicesFacePet = true;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
    w.testState = 'thinking';
  });
  await page.clock.runFor(5000);
  await expect(page.locator('.ai-status')).toHaveText('Codex 正在思考');
  const first = await canvas(page);
  await page.clock.runFor(130);
  expect(await canvas(page)).not.toBe(first);
});
