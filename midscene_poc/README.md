# Midscene PoC — H5 页面 AI 视觉自动化验证

目标：在**外网**用阿里云公有云 `qwen-vl-max-latest`，验证
「**H5 页面 + Midscene + Qwen-VL**」这条链路能不能跑通、定位准不准、报告好不好用。
跑通后再讨论怎么融进现有的「APP UI 自动化平台」。

> 这是独立 PoC 目录，**不影响** `D:\app_test_new` 现有 Flask/Vue 项目。

## 技术栈
- Node.js（已确认本机 v24）+ Playwright（自带 Chromium，无需真机/adb）
- Midscene `@midscene/web`：纯视觉、自然语言驱动
- 模型：DashScope `qwen-vl-max-latest`（OpenAI 兼容接口）

## 三步跑起来

```powershell
# 1. 装依赖
cd D:\app_test_new\midscene_poc
npm install            # 注意：国内网络下 Chromium 会下载失败（见下方说明），不影响

# 2. 配模型 key
Copy-Item .env.example .env
#   编辑 .env，把 MIDSCENE_MODEL_API_KEY 填成你的 DashScope key

# 3. 先跑冒烟（不依赖贷款H5，验证模型通不通）
npm run smoke
```

> **关于浏览器（重要）**：国内网络访问 `cdn.playwright.dev` 下载不了 Chromium
> （npmmirror 镜像也缺最新构建）。本项目已改为**直接用系统已装的 Chrome**——
> 见 `playwright.config.ts` 里的 `channel: 'chrome'`。所以 `npm install` 末尾的
> Chromium 下载报错可以**忽略**，只要本机装了 Chrome 即可。已验证 Chrome 149 可用。

跑通后：浏览器会自动打开 → AI 自动搜索 → 断言通过；
报告在 `midscene_run/report/*.html`（也可 `npm run report` 看 Playwright 报告）。

## 跑贷款 H5 真实流程
1. `.env` 里把 `LOAN_H5_URL` 改成贷款 H5 测试环境登录页
2. 改 `e2e/loan-h5.spec.ts` 里的测试账号/密码
3. `npm run loan`

## 两种写法
- **代码方式**：`e2e/*.spec.ts`（Playwright + Midscene，灵活、可调试）
- **YAML 方式**：`yaml/login.yaml` → `npm run yaml`（零代码，贴合“自然语言→脚本”定位，未来可由前端生成）

## 验证要点（给领导汇报用）
1. ✅ 模型能否**正确定位并点击**（核心，决定 27B/72B 选型）
2. ✅ 自然语言**断言**是否可靠（密码遮罩、登录成功判定）
3. ✅ **报告**可视化效果（每步截图 + AI 决策过程）
4. ⏱️ 单步耗时 / token 成本（评估批量跑的成本）

## 注意
- 外网 PoC 用公有云 key，**勿放真实生产数据**；正式上线再切内网 Qwen-VL（数据不出内网，符合金融合规）。
- 若内网模型是纯文本版（非 VL），**不可用**；必须是视觉版。
