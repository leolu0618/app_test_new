// ============================================================
// 安卓「resource-id 缓存 + 自愈」执行器（方案 B + C）
//   首次:Midscene aiLocate 定位 → 从 uiautomator dump 抓该位置元素的 resource-id/text/desc → 缓存
//   复用:dump 新页面 → 按缓存的 resource-id/text 找当前位置 → tap(不调 AI,抗布局漂移)
//   自愈:缓存元素在新 dump 里找不到 → 回退 Midscene aiLocate 重定位 → 更新缓存
//   断言:始终 aiAssert(AI 判定,不缓存)
//
// 步骤:{tap:"目标"} | {input:"值",on:"框"} | {assert:"断言"} | {ai:"自然语言(始终AI)"} | {back:true}
// ============================================================
import { AndroidAgent, AndroidDevice, overrideAIConfig } from '@midscene/android';
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import dotenv from 'dotenv';

process.env.ANDROID_HOME = process.env.ANDROID_HOME || 'D:\\android-sdk';
dotenv.config();
const ADB = path.join(process.env.ANDROID_HOME, 'platform-tools', 'adb.exe');

function emit(o, c) { process.stdout.write('\nMIDSCENE_RESULT:' + JSON.stringify(o) + '\n'); process.exit(c); }

const job = JSON.parse(readFileSync(process.argv[2], 'utf-8'));
const udid = job.udid;
if (job.model) overrideAIConfig({ MIDSCENE_MODEL_NAME: job.model, ...(job.modelFamily ? { MIDSCENE_MODEL_FAMILY: job.modelFamily } : {}) }, true);

const cacheDir = path.resolve('midscene_run/coord-cache');
mkdirSync(cacheDir, { recursive: true });
const cacheFile = path.join(cacheDir, `${job.cacheId || 'default'}.json`);
const cache = existsSync(cacheFile) ? JSON.parse(readFileSync(cacheFile, 'utf-8')) : {};
const saveCache = () => writeFileSync(cacheFile, JSON.stringify(cache, null, 2));

const adb = (...a) => execFileSync(ADB, ['-s', udid, ...a], { timeout: 20000, encoding: 'utf-8', maxBuffer: 1024 * 1024 * 8 });
const tap = (x, y) => adb('shell', 'input', 'tap', String(Math.round(x)), String(Math.round(y)));
const typeText = (t) => adb('shell', 'input', 'text', t);
const sleep = (ms) => new Promise(s => setTimeout(s, ms));

// 抓取 accessibility tree
function dumpUI() {
  adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml');
  return adb('shell', 'cat', '/sdcard/ui.xml');
}
// 解析所有 node 的属性 + bounds
function parseNodes(xml) {
  const nodes = [];
  const re = /<node\s+([^>]*?)\/?>/g;
  let m;
  while ((m = re.exec(xml))) {
    const attrs = {};
    for (const a of m[1].matchAll(/(\w[\w-]*)="([^"]*)"/g)) attrs[a[1]] = a[2];
    const b = (attrs.bounds || '').match(/\[(\d+),(\d+)\]\[(\d+),(\d+)\]/);
    if (!b) continue;
    const l = +b[1], t = +b[2], r = +b[3], bo = +b[4];
    nodes.push({
      resourceId: attrs['resource-id'] || '', text: attrs.text || '',
      desc: attrs['content-desc'] || '', cls: attrs.class || '',
      clickable: attrs.clickable === 'true',
      cx: (l + r) / 2, cy: (t + bo) / 2, area: (r - l) * (bo - t),
      l, t, r, b: bo,
    });
  }
  return nodes;
}
// 找包含坐标(x,y)的最小可点节点 → 返回节点(含标识+精准中心)
function nodeAtPoint(nodes, x, y) {
  const hit = nodes
    .filter(n => x >= n.l && x <= n.r && y >= n.t && y <= n.b)
    .sort((a, b) => a.area - b.area);
  // 优先：最小且本身可点；其次最小且带 id/text/desc；再次最小
  const clickable = hit.find(n => n.clickable && (n.resourceId || n.text || n.desc));
  const withId = hit.find(n => n.resourceId || n.text || n.desc);
  return clickable || withId || hit[0] || null;
}
// 按缓存标识在新 dump 里找当前位置
function findByCache(nodes, c) {
  let n = null;
  if (c.resourceId) n = nodes.find(x => x.resourceId === c.resourceId && (!c.text || x.text === c.text));
  if (!n && c.text) n = nodes.find(x => x.text === c.text);
  if (!n && c.desc) n = nodes.find(x => x.desc === c.desc);
  return n ? { x: n.cx, y: n.cy } : null;
}

const steps = [];
const agent_locate = async (agent, target) => {
  try {
    const r = await agent.aiLocate(target);
    if (r.center) return { x: r.center[0] ?? r.center.x, y: r.center[1] ?? r.center.y };
    if (r.rect) return { x: r.rect.left + r.rect.width / 2, y: r.rect.top + r.rect.height / 2 };
  } catch { /* 定位不到 */ }
  return null;
};

try {
  const device = new AndroidDevice(udid);
  await device.connect();
  const agent = new AndroidAgent(device);
  if (job.launch) await agent.launch(job.launch);

  for (const item of job.flow || []) {
    const t0 = Date.now();

    if ('assert' in item) {
      const res = await agent.aiAssert(item.assert, undefined, { keepRawResponse: true });
      const pass = res ? res.pass !== false : true;
      const judge = (res && (res.thought || res.message)) || '';
      steps.push({ type: 'assert', text: item.assert, ok: pass, ms: Date.now() - t0, judge });
      if (!pass) { saveCache(); emit({ status: 'failed', udid, steps, error: judge }, 1); }
      continue;
    }
    if ('back' in item) {
      adb('shell', 'input', 'keyevent', '4');
      steps.push({ type: 'back', text: '返回', ok: true, ms: Date.now() - t0 });
      await sleep(800); continue;
    }
    if ('ai' in item) {
      await agent.aiAction(item.ai);
      steps.push({ type: 'ai', text: item.ai, ok: true, ms: Date.now() - t0, mode: 'AI' });
      continue;
    }

    // tap / input：resource-id 缓存 + 自愈
    const isInput = 'input' in item;
    const target = isInput ? (item.on || item.input) : item.tap;
    const key = `${isInput ? 'input' : 'tap'}:${target}`;
    const hadCache = !!cache[key];   // 进来前是否已有缓存(用于区分 首次AI / 自愈)
    let center = null, mode = '';

    if (hadCache) {
      const nodes = parseNodes(dumpUI());
      center = findByCache(nodes, cache[key]);   // 按缓存 id 找当前位置
      if (center) mode = 'cache';
    }
    if (!center) {
      // 首次(无缓存) 或 自愈(有缓存但失效)：AI 定位 → 抓该位置元素标识 → 更新缓存
      const aiCenter = await agent_locate(agent, target);
      if (!aiCenter) {
        if (item.optional) {   // 可选步骤定位不到：跳过,不中止
          steps.push({ type: isInput ? 'input' : 'tap', text: target, ok: true, skipped: true, ms: Date.now() - t0, mode: 'skip' });
          await sleep(300); continue;
        }
        saveCache(); emit({ status: 'failed', udid, steps: [...steps, { type: isInput ? 'input' : 'tap', text: target, ok: false, ms: Date.now() - t0 }], error: '定位失败: ' + target }, 1);
      }
      // 对齐到 accessibility 节点：点"元素中心"而非 AI 原始坐标(更精准,不偏),并缓存其 id
      center = aiCenter;
      try {
        const node = nodeAtPoint(parseNodes(dumpUI()), aiCenter.x, aiCenter.y);
        if (node) {
          cache[key] = { resourceId: node.resourceId, text: node.text, desc: node.desc, cls: node.cls };
          center = { x: node.cx, y: node.cy };   // 用节点中心点击
        }
      } catch { /* dump 失败则退回用 AI 坐标 */ }
      mode = hadCache ? 'healed' : 'firstAI';   // 有缓存却走到这=自愈;否则=首次AI
    }

    tap(center.x, center.y);
    if (isInput) { await sleep(500); typeText(item.input); }
    steps.push({ type: isInput ? 'input' : 'tap', text: isInput ? `${item.input} → ${item.on || ''}` : item.tap, ok: true, ms: Date.now() - t0, mode });
    await sleep(800);
  }

  saveCache();
  emit({ status: 'passed', udid, cacheFile, steps }, 0);
} catch (e) {
  saveCache();
  emit({ status: 'failed', udid, steps, error: (e && e.message || String(e)).split('\n').slice(0, 2).join(' ') }, 1);
}
