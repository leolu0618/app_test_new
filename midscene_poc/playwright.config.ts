import { defineConfig, devices } from '@playwright/test';
import dotenv from 'dotenv';

// 加载 .env 里的模型配置
dotenv.config();

export default defineConfig({
  testDir: './e2e',
  timeout: 120 * 1000,           // AI 操作较慢，单用例给足 2 分钟
  expect: { timeout: 30 * 1000 },
  fullyParallel: false,          // PoC 阶段串行，方便观察
  retries: 0,
  reporter: [
    ['list'],
    // Midscene 自带的可视化报告（含每步截图 + AI 思考过程）
    ['@midscene/web/playwright-reporter', { type: 'merged' }],
  ],
  use: {
    // 模拟手机端，等价手机浏览器里打开 H5
    ...devices['Pixel 7'],
    channel: 'chrome',           // 用系统已装的 Chrome，免下载 Chromium（国内网络下不来）
    headless: false,             // PoC 阶段开浏览器窗口，肉眼看 AI 怎么点
    actionTimeout: 0,
    trace: 'on-first-retry',
  },
});
