import { test } from './fixture';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

/**
 * 演示用例：仿真「普惠信贷」H5 全流程
 *   登录 → 进入借款 → 填写金额/期限/用途 → 提交 → 断言审批结果
 *
 * 全程自然语言驱动，无任何选择器；用本地仿真 H5 页面，不依赖外网/真实环境。
 * 运行： npm run demo
 */
const H5_URL = pathToFileURL(
  path.resolve('demo/loan-h5/index.html'),
).href;

test('普惠信贷H5：登录并申请借款（自动审批通过）', async ({
  page,
  aiInput,
  aiTap,
  aiAssert,
}) => {
  await page.goto(H5_URL);

  // —— 登录 ——
  await aiInput('13800001111', '手机号输入框');
  await aiInput('Test@2026', '登录密码输入框');
  await aiTap('登录按钮');
  await aiAssert('已登录成功，进入首页，显示“我的可借额度”和“我要借款”');

  // —— 发起借款 ——
  await aiTap('我要借款按钮');
  await aiInput('30000', '借款金额输入框');
  await aiTap('借款期限里的“12 期”选项');
  await aiTap('借款用途里的“日常消费”选项');
  await aiTap('提交申请按钮');

  // —— 断言审批结果（金额 3 万 ≤ 5 万，应自动通过）——
  await aiAssert('审批结果页显示“审批通过”，且借款金额为 30,000 元、期限为 12 期');
});
