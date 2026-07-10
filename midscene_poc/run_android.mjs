// ============================================================
// Midscene 安卓执行器（多渠道：H5 之外的安卓真机/模拟器渠道）
// 用法： node run_android.mjs <job.json>
//   job.json:
//   {
//     "udid": "emulator-5556",          // 可选，默认取第一个连接的设备
//     "launch": "com.android.settings", // 可选，先启动某 App 或打开某 URL
//     "model": "...", "modelFamily": "...",  // 可选，按次切模型
//     "flow": [ {"ai":"..."} | {"assert":"..."} ]
//   }
// 约定：stdout 打印 MIDSCENE_RESULT:<json>，与 H5 执行器一致，后端可复用解析。
// 红线：用官方 @midscene/android 原生能力，不自研。
// ============================================================
import { AndroidAgent, AndroidDevice, getConnectedDevices, overrideAIConfig } from '@midscene/android';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import dotenv from 'dotenv';

// adb 环境（雷电/真机均可）
process.env.ANDROID_HOME = process.env.ANDROID_HOME || 'D:\\android-sdk';
dotenv.config();

function emit(obj, code) {
  process.stdout.write('\nMIDSCENE_RESULT:' + JSON.stringify(obj) + '\n');
  process.exit(code);
}

const jobPath = process.argv[2];
if (!jobPath) emit({ status: 'failed', error: '缺少 job.json', steps: [] }, 1);
let job;
try { job = JSON.parse(readFileSync(jobPath, 'utf-8')); }
catch (e) { emit({ status: 'failed', error: '读取 job 失败: ' + e.message, steps: [] }, 1); }

const usedModel = job.model || process.env.MIDSCENE_MODEL_NAME || '';
if (job.model) {
  const cfg = { MIDSCENE_MODEL_NAME: job.model };
  if (job.modelFamily) cfg.MIDSCENE_MODEL_FAMILY = job.modelFamily;
  overrideAIConfig(cfg, true);
}

const steps = [];
let device;

// 结尾退出 App：用 adb force-stop，快且稳（非 AI 动作）
function maybeCloseApp(udid, job) {
  if (!job.closeApp) return;
  try {
    const adb = path.join(process.env.ANDROID_HOME || 'D:\\android-sdk', 'platform-tools', 'adb.exe');
    execFileSync(adb, ['-s', udid, 'shell', 'am', 'force-stop', job.closeApp], { timeout: 15000 });
  } catch { /* 退出失败不影响主结果 */ }
}

async function aiHumanReason(agent, text) {
  try {
    const r = await agent.aiQuery('用一句简洁中文说明：当前界面为什么无法完成“' + text + '”这一步？只说原因。');
    if (typeof r === 'string') return r.trim();
    if (r && typeof r === 'object') return Object.values(r).join('；');
    return '';
  } catch { return ''; }
}

try {
  let udid = job.udid;
  if (!udid) {
    const list = await getConnectedDevices();
    if (!list || !list.length) emit({ status: 'failed', error: '未发现已连接的安卓设备', steps: [] }, 1);
    udid = list[0].udid;
  }

  device = new AndroidDevice(udid);
  await device.connect();
  // 缓存复用：首跑 AI 定位并存缓存；后续命中缓存跳过 AI(快)；失效则 AI 重定位(自愈)并更新
  if (job.cacheId) process.env.MIDSCENE_CACHE = '1';
  const agent = new AndroidAgent(device, job.cacheId ? { cacheId: job.cacheId } : undefined);

  if (job.launch) await agent.launch(job.launch);

  // 步骤分发：tap/input 即时动作(快)；ai 规划模式(灵活,慢)；assert 由 AI 判定
  // optional=true：失败即跳过、不中止(用于"可有可无"的步骤，如切换登录方式/勾协议)
  for (const item of job.flow || []) {
    let type, text;
    const t0 = Date.now();
    try {
      if ('assert' in item) { type = 'assert'; text = item.assert; await agent.aiAssert(text); }
      else if ('tap' in item) { type = 'tap'; text = item.tap; await agent.aiTap(item.tap); }
      else if ('input' in item) { type = 'input'; text = `${item.input} → ${item.on || ''}`; await agent.aiInput(item.input, item.on); }
      else { type = 'ai'; text = item.ai; await agent.aiAction(item.ai); }
      steps.push({ type, text, ok: true, ms: Date.now() - t0 });
    } catch (e) {
      const raw = (e && e.message ? e.message : String(e)).split('\n').slice(0, 3).join(' ').trim();
      if (item.optional) {
        steps.push({ type, text, ok: true, skipped: true, ms: Date.now() - t0, note: '可选步骤未命中，已跳过' });
        continue;
      }
      const aiReason = await aiHumanReason(agent, text);
      steps.push({ type, text, ok: false, ms: Date.now() - t0, reason: raw, aiReason: aiReason || raw });
      const reportFile = agent.reportFile || '';
      maybeCloseApp(udid, job);
      emit({ status: 'failed', reportFile, model: usedModel, channel: 'android', udid, steps, error: steps[steps.length - 1].aiReason }, 1);
    }
  }

  const reportFile = agent.reportFile || '';
  maybeCloseApp(udid, job);   // 结尾退出 App（对应原 Appium 流程最后的“退出App”）
  emit({ status: 'passed', reportFile, model: usedModel, channel: 'android', udid, steps, error: null }, 0);
} catch (e) {
  emit({ status: 'failed', model: usedModel, channel: 'android', error: (e && e.message) || String(e), steps }, 1);
}
