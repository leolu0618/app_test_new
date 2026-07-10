// ============================================================
// Midscene 执行器（供后端 Flask 通过 subprocess 调用）
//
// 用法：  node run_nl.mjs <job.json>
//   job.json 形如：
//   {
//     "url": "https://... 或 file:///...",
//     "viewport": { "width": 412, "height": 915 },   // 可选，默认手机端
//     "model": "qwen3-vl-plus",                        // 可选，按次切换模型（不绑厂商）
//     "modelFamily": "qwen3-vl",                       // 可选，与 model 配套
//     "flow": [
//       { "ai": "在手机号输入框输入 13800001111" },
//       { "assert": "登录成功，进入首页显示可借额度" }
//     ]
//   }
//
// 约定（给 Flask 读）：stdout 打印一行 MIDSCENE_RESULT:<json>
//   { "status":"passed"|"failed", "reportFile":"...", "model":"...",
//     "steps":[{type,text,ok,ms,reason?,aiReason?}], "error":null }
// 退出码：成功 0 / 失败 1。
//
// 红线：执行内核与自愈均用官方 @midscene/web 原生能力，不自研。
// ============================================================
import { chromium } from 'playwright';
import { PlaywrightAgent, overrideAIConfig } from '@midscene/web/playwright';
import { readFileSync } from 'node:fs';
import dotenv from 'dotenv';

dotenv.config();

function emit(obj, code) {
  process.stdout.write('\nMIDSCENE_RESULT:' + JSON.stringify(obj) + '\n');
  process.exit(code);
}

const jobPath = process.argv[2];
if (!jobPath) emit({ status: 'failed', error: '缺少 job.json 参数', steps: [] }, 1);

let job;
try {
  job = JSON.parse(readFileSync(jobPath, 'utf-8'));
} catch (e) {
  emit({ status: 'failed', error: '读取 job.json 失败: ' + e.message, steps: [] }, 1);
}

// 模型切换（特性④）：按次覆盖模型配置，零硬编码、不绑厂商
const usedModel = job.model || process.env.MIDSCENE_MODEL_NAME || '';
if (job.model) {
  const cfg = { MIDSCENE_MODEL_NAME: job.model };
  if (job.modelFamily) cfg.MIDSCENE_MODEL_FAMILY = job.modelFamily;
  // extendMode=true：仅覆盖模型名/家族，保留 .env 里的 base_url / api_key（否则会被整体替换掉）
  overrideAIConfig(cfg, true);
}

const vp = job.viewport || { width: 412, height: 915 };
const steps = [];
let browser;

// 实时进度上报：每步开始/结束都打印一行，供后端流式读取并下发前端
function progress(current) {
  process.stdout.write('\nMIDSCENE_PROGRESS:' + JSON.stringify({ steps, current: current || null }) + '\n');
}

// AI 失败兜底（特性③）：失败时让 AI 用一句人话说明原因
async function aiHumanReason(agent, text) {
  try {
    const r = await agent.aiQuery(
      '用一句简洁中文说明：当前页面为什么无法完成“' + text + '”这一步？只说原因，不要客套。',
    );
    if (typeof r === 'string') return r.trim();
    if (r && typeof r === 'object') return Object.values(r).join('；');
    return '';
  } catch {
    return '';
  }
}

try {
  browser = await chromium.launch({ channel: 'chrome', headless: false });
  const context = await browser.newContext({
    viewport: vp,
    userAgent:
      'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 Chrome/120 Mobile',
    isMobile: true,
    hasTouch: true,
  });
  const page = await context.newPage();
  await page.goto(job.url, { waitUntil: 'load', timeout: 60000 });

  // 缓存复用：首跑用 AI 定位并存缓存；后续跑命中缓存跳过 AI(快)；失效则 AI 重定位(自愈)并更新
  if (job.cacheId) process.env.MIDSCENE_CACHE = '1';
  const agent = new PlaywrightAgent(page, job.cacheId ? { cacheId: job.cacheId } : undefined);

  for (const item of job.flow || []) {
    const isAssert = 'assert' in item;
    const text = isAssert ? item.assert : item.ai;
    const t0 = Date.now();
    progress({ index: steps.length, type: isAssert ? 'assert' : 'ai', text });  // 该步开始
    try {
      if (isAssert) {
        // AI 结果判定（特性②）：aiAssert 由模型看截图语义判断，非写死断言
        // keepRawResponse 拿到 AI 的判定思路 thought —— 成功/失败都可视化展示
        const res = await agent.aiAssert(text, undefined, { keepRawResponse: true });
        const pass = res ? res.pass !== false : true;
        const judge = (res && (res.thought || res.message)) || '';
        if (!pass) {
          // 未抛但判定为假：按失败处理，带上 AI 判定思路
          steps.push({ type: 'assert', text, ok: false, ms: Date.now() - t0, judge, aiReason: judge });
          const reportFile = agent.reportFile || '';
          await browser.close();
          emit({ status: 'failed', reportFile, model: usedModel, steps, error: judge }, 1);
        }
        steps.push({ type: 'assert', text, ok: true, ms: Date.now() - t0, judge });  // 成功也带 AI 判定思路
      } else {
        await agent.aiAction(text);
        steps.push({ type: 'ai', text, ok: true, ms: Date.now() - t0 });
      }
      progress(null);  // 该步完成
    } catch (e) {
      const raw = (e && e.message ? e.message : String(e)).split('\n').slice(0, 3).join(' ').trim();
      // 断言抛异常：错误信息本身就是 AI 判定理由；操作失败：再问 AI 一句人话
      const aiReason = isAssert ? raw : (await aiHumanReason(agent, text) || raw);
      steps.push({
        type: isAssert ? 'assert' : 'ai',
        text, ok: false, ms: Date.now() - t0,
        reason: raw,
        aiReason,
        judge: isAssert ? raw : undefined,
      });
      const reportFile = agent.reportFile || '';
      await browser.close();
      emit({ status: 'failed', reportFile, model: usedModel, steps,
             error: steps[steps.length - 1].aiReason }, 1);
    }
  }

  const reportFile = agent.reportFile || '';
  await browser.close();
  emit({ status: 'passed', reportFile, model: usedModel, steps, error: null }, 0);
} catch (e) {
  try { if (browser) await browser.close(); } catch {}
  emit({ status: 'failed', model: usedModel, error: (e && e.message) || String(e), steps }, 1);
}
