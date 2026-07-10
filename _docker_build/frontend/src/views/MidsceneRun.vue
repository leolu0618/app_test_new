<template>
  <div class="midscene-run">
    <div class="page-header">
      <h2>执行测试</h2>
      <p class="sub">输入自然语言步骤或载入已保存用例，AI 自动操作页面并生成可回放报告——无需写脚本。</p>
    </div>

    <el-card class="run-container">
      <el-form label-width="100px">
        <el-form-item label="页面地址">
          <el-input v-model="url" placeholder="被测 H5 地址，如 https://... 或 file:///..." />
        </el-form-item>

        <el-form-item label="案例名称">
          <el-input v-model="caseName" placeholder="请输入案例名称" />
        </el-form-item>

        <el-form-item label="AI 模型">
          <el-select v-model="model" placeholder="选择模型" style="width: 280px">
            <el-option v-for="m in models" :key="m.name" :label="m.label" :value="m.name" />
          </el-select>
          <span class="hint" style="margin-left:10px">换模型即切，不绑厂商</span>
        </el-form-item>

        <el-form-item label="测试步骤">
          <el-input type="textarea" :rows="10" v-model="queryInput" :placeholder="placeholderText" />
          <div class="hint">每行一步；以「验证/断言/检查/确认/期望」开头的行会被识别为断言。</div>
          <div class="hint hint-cache">💡 同名用例首次运行较慢（AI 逐步定位并建立缓存），之后再跑会自动复用缓存、快很多；页面改版导致缓存失效时会自动用 AI 重新定位（自愈）。</div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="isRunning" :disabled="!canRun" @click="run">
            {{ isRunning ? '执行中...' : '开始执行' }}
          </el-button>
          <el-button v-if="reportUrl" type="success" @click="openReport">查看完整报告</el-button>
          <el-button v-if="reportUrl" @click="exportReport">导出报告</el-button>
          <el-button :disabled="!canRun" @click="saveCase">保存为用例</el-button>
        </el-form-item>
      </el-form>

      <div v-if="status" class="status-section">
        <span class="status-label">状态：</span>
        <el-tag :type="statusTagType(status)" effect="dark">{{ statusLabels[status] || status }}</el-tag>
      </div>

      <div v-if="steps.length || current" class="steps-section">
        <h3>AI 理解并执行的步骤</h3>
        <ul class="steps">
          <li v-for="(s, i) in steps" :key="i" :class="{ failed: s.ok === false }">
            <span class="idx">{{ i + 1 }}</span>
            <span class="badge" :class="s.ok === false ? 'x' : 'ok'">{{ s.ok === false ? '✗' : '✓' }}</span>
            <span class="type">{{ s.type === 'assert' ? '断言' : '操作' }}</span>
            <span class="text">{{ s.text }}</span>
            <span class="ms" v-if="s.ms">{{ s.ms }}ms</span>
            <div class="judge" v-if="s.type === 'assert' && s.ok !== false && s.judge">🔎 AI 判定：{{ s.judge }}</div>
            <div class="reason" v-if="s.ok === false && (s.aiReason || s.reason)">🤖 AI 说明：{{ s.aiReason || s.reason }}</div>
          </li>
          <li v-if="current && status === 'running'" class="running">
            <span class="idx">{{ steps.length + 1 }}</span>
            <span class="badge spin">⏳</span>
            <span class="type">{{ current.type === 'assert' ? '断言' : '操作' }}</span>
            <span class="text">{{ current.text }}</span>
            <span class="ms">开始执行中…</span>
          </li>
        </ul>

        <div v-if="status !== 'running' && steps.length" class="summary-bar">
          <el-tag :type="statusTagType(status)" effect="dark">{{ statusLabels[status] || status }}</el-tag>
          <span class="summary-text">{{ stepsOk }}/{{ steps.length }} 步通过</span>
        </div>
        <div v-if="reportUrl" class="report-embed">
          <h4>测试报告（截图回放）</h4>
          <iframe :src="reportUrl" class="report-frame"></iframe>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { API, store, statusLabels, statusTagType } from '../store'

export default {
  name: 'MidsceneRun',
  data() {
    return {
      url: 'http://localhost:5001/demo/huidongni-h5/index.html',
      caseName: '惠懂你-登录申请',
      queryInput: '',
      model: 'qwen3-vl-plus',
      models: [],
      isRunning: false,
      status: '',
      steps: [],
      current: null,
      reportUrl: '',
      reportId: '',
      polling: null,
      statusLabels,
      placeholderText: `例如（对标惠懂你小微企业经营贷）：
在手机号输入框输入 13800001111
在登录密码输入框输入 Test@2026
点击登录按钮
验证 进入借款申请页，显示预估可借额度和年化利率3.45%
在企业名称输入框输入 测试小微企业有限公司
在借款金额输入框输入 200000
点击借款期限里的24期
点击借款用途里的经营周转
点击提交申请按钮
验证 审批通过，金额200,000元、年化利率3.45%`
    }
  },
  computed: {
    canRun() { return this.url.trim() && this.caseName.trim() && this.queryInput.trim() },
    stepsOk() { return this.steps.filter(s => s.ok !== false).length },
  },
  methods: {
    statusTagType,
    looksLikeLoanRuleText(text) {
      const raw = String(text || '')
      const lines = raw.split('\n').map(l => l.trim()).filter(Boolean)
      const ruleLines = lines.filter(l => /^[-*]/.test(l) || /\u89c4\u5219|\u4e0d\u8d85\u8fc7|\u5927\u4e8e|\u8d85\u8fc7|\u652f\u6301|\u5f85\u4eba\u5de5|\u4eba\u5de5\u5ba1\u6838/.test(l)).length
      const hasConcreteStep = /\u8f93\u5165|\u70b9\u51fb|\u9009\u62e9|\u586b\u5199|\u9a8c\u8bc1|\u65ad\u8a00|\u68c0\u67e5|\u786e\u8ba4/.test(raw)
      return ruleLines >= 3 && !hasConcreteStep
    },
    parseFlow(text) {
      const assertHints = ['验证', '断言', '检查', '确认', '期望', '应当', '应该']
      return text.split('\n').map(l => l.trim()).filter(l => l.length > 0)
        .map(l => l.replace(/^\d+\s*[.、)]\s*/, '').replace(/^[-*]\s*/, '').trim())
        .filter(l => l.length > 0)
        .map(l => {
          const hit = assertHints.find(h => l.startsWith(h))
          if (hit) { const body = l.slice(hit.length).replace(/^[:：\s]*/, '').trim() || l; return { assert: body } }
          return { ai: l }
        })
    },
    async run() {
      if (this.looksLikeLoanRuleText(this.queryInput)) {
        this.$message.warning('检测到当前填写的是规则说明，不是可执行步骤。请到 AI生成测试场景 拆成组合，或在执行测试页写明确金额/期限/用途/断言。')
        return
      }
      const flow = this.parseFlow(this.queryInput)
      if (!flow.length) { this.$message.warning('请填写测试步骤'); return }
      this.isRunning = true; this.status = 'running'; this.steps = []; this.current = null
      this.reportUrl = ''; this.reportId = ''
      try {
        const { data } = await axios.post(`${API}/midscene/run`, {
          url: this.url.trim(), name: this.caseName.trim(), model: this.model, flow
        })
        this.reportId = data.report_id
        this.pollStatus()
      } catch (e) {
        this.isRunning = false; this.status = 'failed'
        this.$message.error('启动失败：' + (e.response?.data?.error || e.message))
      }
    },
    pollStatus() {
      if (this.polling) clearInterval(this.polling)
      this.polling = setInterval(async () => {
        try {
          const { data } = await axios.get(`${API}/midscene/status/${this.reportId}`)
          this.status = data.status; this.steps = data.steps || []; this.current = data.current || null
          if (data.report_url) this.reportUrl = `${API}${data.report_url}`
          if (data.status !== 'running') {
            clearInterval(this.polling); this.isRunning = false
            if (data.status === 'completed') this.$message.success('执行完成')
            else this.$message.error('执行失败，可查看报告或下方失败原因')
          }
        } catch (err) { console.error('轮询错误', err) }
      }, 2000)
    },
    openReport() { if (this.reportId) this.$router.push({ name: 'MidsceneReport', params: { id: this.reportId } }) },
    exportReport() {
      const a = document.createElement('a'); a.href = `${this.reportUrl}?download=1`; a.click()
    },
    async saveCase() {
      try {
        await axios.post(`${API}/midscene/cases`, {
          name: this.caseName.trim(), url: this.url.trim(), model: this.model,
          channel: 'h5', flow: this.parseFlow(this.queryInput)
        })
        this.$message.success('已保存为用例，可在「用例列表」查看')
      } catch (e) { this.$message.error('保存失败：' + (e.response?.data?.error || e.message)) }
    },
    fillFromCase(c) {
      this.caseName = c.name; this.url = c.url
      if (c.model) this.model = c.model
      this.queryInput = c.flow.map(s => (s.assert ? '验证 ' + s.assert : s.ai)).join('\n')
    },
  },
  async mounted() {
    // 从「用例列表」载入的用例（跨页传递）；否则用默认惠懂你被测系统
    if (store.pendingCase) {
      this.fillFromCase(store.pendingCase)
      store.pendingCase = null
    } else {
      this.url = `http://localhost:5001/demo/huidongni-h5/index.html`
    }
    try {
      const { data } = await axios.get(`${API}/midscene/models`)
      if (Array.isArray(data) && data.length) {
        this.models = data
        if (!data.find(m => m.name === this.model)) this.model = data[0].name
      }
    } catch (e) {
      this.models = [{ name: this.model, family: 'qwen3-vl', label: this.model }]
    }
  },
  beforeUnmount() { if (this.polling) clearInterval(this.polling) },
}
</script>

<style scoped>
.midscene-run { max-width: 1100px; margin: auto; padding: 20px; }
.page-header h2 { margin-bottom: 4px; }
.page-header .sub { color: #888; font-size: 14px; }
.run-container { margin-top: 16px; }
.hint-cache { color: #2b6cff; background: #eaf1ff; padding: 6px 10px; border-radius: 6px; margin-top: 6px; line-height: 1.6; }
.hint { color: #999; font-size: 12px; margin-top: 6px; }
.status-section { margin-top: 20px; display: flex; align-items: center; gap: 10px; }
.status-label { font-weight: bold; }
.summary-bar { display: flex; align-items: center; gap: 12px; margin-top: 16px; }
.summary-bar .summary-text { font-weight: 600; color: #444; }
.report-embed { margin-top: 18px; }
.report-embed h4 { margin-bottom: 8px; color: #2b6cff; }
.report-frame { width: 100%; height: 600px; border: 1px solid #dee0e3; border-radius: 8px; }
.steps li.running { background: #fff7e6; border-color: #ffd591; }
.steps .badge.spin { animation: spin 1.2s linear infinite; display: inline-block; }
@keyframes spin { to { transform: rotate(360deg); } }
.steps-section { margin-top: 24px; }
.steps { list-style: none; padding: 0; }
.steps li { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; padding: 10px 12px; border: 1px solid #eee; border-radius: 8px; margin-bottom: 8px; background: #fafafa; }
.steps li.failed { background: #fef0f0; border-color: #fbc4c4; }
.steps .idx { width: 22px; height: 22px; line-height: 22px; text-align: center; border-radius: 50%; background: #e6e8eb; font-size: 12px; }
.steps .badge.ok { color: #00b42a; font-weight: bold; }
.steps .badge.x { color: #f5424c; font-weight: bold; }
.steps .type { font-size: 12px; color: #2b6cff; background: #eaf1ff; padding: 2px 8px; border-radius: 4px; }
.steps .text { flex: 1; min-width: 200px; }
.steps .ms { color: #999; font-size: 12px; }
.steps .reason { width: 100%; color: #f5424c; font-size: 13px; padding-left: 32px; }
.steps .judge { width: 100%; color: #00956b; background: #eafaf3; font-size: 13px; padding: 4px 8px 4px 32px; border-radius: 4px; margin-top: 4px; }
</style>
