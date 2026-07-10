import { test, expect } from './fixture';

/**
 * 贷款 H5 PoC 模板：把现有平台「自然语言登录流程」用 Midscene 重写一遍。
 * 对照原项目 app/app_agent.py 里那段登录用例的思路：
 *   未登录 → 点登录 → 输手机号 → 输密码 → 确认登录 → 断言登录成功
 *
 * 用法：
 *   1. 在 .env 里把 LOAN_H5_URL 改成你们贷款 H5 测试环境的登录页地址
 *   2. 把下面的手机号/密码换成测试账号
 *   3. npm run loan
 */
const LOAN_H5_URL = process.env.LOAN_H5_URL || '';

test.skip(!LOAN_H5_URL, '未配置 LOAN_H5_URL，跳过贷款 H5 用例（先跑 smoke 验证模型）');

test('贷款H5：账号密码登录全流程', async ({
  page,
  ai,
  aiInput,
  aiTap,
  aiAssert,
}) => {
  await page.goto(LOAN_H5_URL);
  await ai('如果有引导弹窗或广告，关掉它');

  // 进入登录
  await aiTap('登录入口（如“登录”“立即登录”按钮）');

  // 切到密码登录方式（若默认是验证码登录）
  await ai('如果当前是验证码登录，切换到“密码登录”');

  // 填表单 —— 测试账号请替换
  await aiInput('18888888888', '手机号输入框');
  await aiInput('Test@2026', '密码输入框');

  // 断言：密码框应为加密遮罩（对照原项目 password_masked 断言）
  await aiAssert('密码输入框的内容是以圆点/星号等加密形式显示的');

  // 提交登录
  await aiTap('确认登录 / 登录按钮');

  // 登录成功断言（对照原项目：出现“退出登录/个人中心”等字样）
  await aiAssert('已登录成功，页面进入了首页或个人中心（出现昵称、退出登录或我的资产等字样）');
});
