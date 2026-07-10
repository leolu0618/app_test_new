import { test as base } from '@playwright/test';
import type { PlayWrightAiFixtureType } from '@midscene/web/playwright';
import { PlaywrightAiFixture } from '@midscene/web/playwright';

// 把 Midscene 的 AI 能力（ai / aiTap / aiInput / aiAssert / aiQuery ...）
// 注入到 Playwright 的 test 上下文里
export const test = base.extend<PlayWrightAiFixtureType>(
  PlaywrightAiFixture({
    waitForNetworkIdleTimeout: 10 * 1000,
  }),
);

export { expect } from '@playwright/test';
