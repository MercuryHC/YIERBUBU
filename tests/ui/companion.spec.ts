import { expect, test, type Page } from '@playwright/test';

async function state(page: Page, value: string) {
  await page.evaluate(value => { (window as any).testState = value; }, value);
  if (value !== 'idle') await expect(page.locator('.ai-status')).toHaveAttribute('data-state', value);
}
async function canvas(page: Page) {
  return page.locator('#bear-scene').evaluate((element: HTMLCanvasElement) => element.toDataURL());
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
  expect(await canvas(page)).not.toBe(waiting);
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

 test('AI gestures are distinct and real key projections survive AI control', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const poses = new Set<string>();
  for (const value of ['thinking', 'working', 'waiting', 'stopped', 'success', 'error']) {
    await state(page, value);
    await page.waitForTimeout(350);
    poses.add(await canvas(page));
    await page.screenshot({ path: `test-results/ai-${value}.png` });
  }
  expect(poses.size).toBe(5);
  await state(page, 'stopped');
  await expect(page.locator('.ai-status')).toBeHidden();
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.keyProjection = true;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  for (const value of ['thinking', 'working', 'waiting']) {
    await state(page, value);
    await page.keyboard.down('f');
    await expect(page.locator('.key-projection-origin[data-source=physical]')).not.toHaveCount(0);
    await page.keyboard.up('f');
    await page.evaluate(() => document.querySelector('#key-projections')!.replaceChildren());
  }
});

test('thinking shows simulated random keycaps without generating keyboard events', async ({ page }) => {
  await page.evaluate(() => {
    const w = window as any;
    w.keyEvents = 0;
    window.addEventListener('keydown', () => w.keyEvents++);
    w.testPreferences.keyProjection = true;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  await state(page, 'thinking');
  await page.waitForTimeout(1400);
  await expect(page.locator('.key-projection-origin[data-source=ai] .projected-keycap').first()).toBeVisible();
  expect(await page.evaluate(() => (window as any).keyEvents)).toBe(0);
  await state(page, 'waiting');
  await page.waitForTimeout(1500);
  await expect(page.locator('.key-projection-origin[data-source=ai]')).toHaveCount(0);
});

test('physical typing preempts simulated keys and resumes only after release', async ({ page }) => {
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.keyProjection = true;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  await state(page, 'thinking');
  await expect(page.locator('[data-source=ai] .projected-keycap').first()).toBeVisible();
  await page.keyboard.down('a');
  await expect(page.locator('[data-source=ai]')).toHaveCount(0);
  await expect(page.locator('[data-source=physical][data-code=KeyA]')).toHaveCount(1);
  await page.waitForTimeout(1100);
  await expect(page.locator('[data-source=ai]')).toHaveCount(0);
  await page.keyboard.up('a');
  await page.waitForTimeout(400);
  await expect(page.locator('[data-source=ai]')).toHaveCount(0);
  await expect(page.locator('[data-source=ai] .projected-keycap').first()).toBeVisible({ timeout: 3000 });
});

test('native mouse and trackpad activity preempt AI typing and then resume', async ({ page }) => {
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.keyProjection = true;
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  await state(page, 'thinking');
  await expect(page.locator('[data-source=ai] .projected-keycap').first()).toBeVisible();
  for (const delta of [{ dx: 30, dy: 20 }, { dx: 0, dy: 0 }]) {
    await page.evaluate(delta => (window as any).testListeners['pet-input']({ payload: { kind: 'mouse', ...delta } }), delta);
    await expect(page.locator('[data-source=ai]')).toHaveCount(0);
    await page.waitForTimeout(450);
    await expect(page.locator('[data-source=ai]')).toHaveCount(0);
    await expect(page.locator('[data-source=ai] .projected-keycap').first()).toBeVisible({ timeout: 3000 });
  }
  await state(page, 'waiting');
  const tea = await canvas(page);
  await page.evaluate(() => (window as any).testListeners['pet-input']({ payload: { kind: 'mouse', dx: 30, dy: 0 } }));
  await page.waitForTimeout(120);
  expect(await canvas(page)).not.toBe(tea);
});

test('Bubu waits with boba and rests with a phone while Yier keeps tea and fishing', async ({ page }) => {
  const kinds = await page.evaluate(async () => {
    const { aiGesture } = await import('/src/ai/animation.ts');
    return ['一二', '布布'].map(character => ['waiting', 'stopped', 'success'].map(state =>
      aiGesture(state, 2600, true, character).head?.kind ?? 'fishing'));
  });
  expect(kinds).toEqual([['tea', 'fishing', 'fishing'], ['boba', 'phone', 'phone']]);
  await page.evaluate(() => {
    const w = window as any;
    w.testPreferences.character = '布布';
    w.testListeners['pet-preferences']({ payload: w.testPreferences });
  });
  await page.waitForTimeout(3000);
  await state(page, 'stopped');
  await expect(page.locator('#bear-scene')).toHaveAttribute('aria-label', /布布.*手机/);
  await state(page, 'idle');
  await expect(page.locator('#bear-scene')).toHaveAttribute('aria-label', /布布.*手机/);
  await page.keyboard.down('h');
  await expect(page.locator('#press-status')).toContainText('按下');
  await page.keyboard.up('h');
});
