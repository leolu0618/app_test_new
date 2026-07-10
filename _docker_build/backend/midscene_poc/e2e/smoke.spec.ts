import { test } from './fixture';

/**
 * 冒烟测试：不依赖你们的贷款 H5，先用一个公网站点验证
 * 「Qwen-VL 模型 + Midscene + Playwright」这条链路本身是否跑得通。
 *
 * 跑通的标志：浏览器自动打开 → 自动在搜索框输入 → 自动点击 → 断言通过，
 * 并在 midscene_run/report 下生成可视化 HTML 报告。
 *
 * 运行： npm run smoke
 */
test('冒烟：百度搜索（验证模型与定位能力）', async ({
  page,
  ai,
  aiInput,
  aiTap,
  aiAssert,
}) => {
  await page.goto('https://m.baidu.com');

  // 纯自然语言驱动，不写任何选择器
  await aiInput('Midscene', '顶部搜索输入框');
  await aiTap('搜索按钮');

  // 等结果加载并断言
  await ai('等待搜索结果列表出现');
  await aiAssert('页面出现了与 Midscene 相关的搜索结果');
});
