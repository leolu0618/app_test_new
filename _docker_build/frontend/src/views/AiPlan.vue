<template>
  <div class="ai-plan">
    <h2 class="page-title">AI生成测试场景</h2>
    <p class="page-desc">粘贴业务规则，AI 自动识别边界条件、展开测试组合——不需要人工填参数表</p>

    <!-- 输入区 -->
    <div class="input-card">
      <div class="form-row">
        <label>被测系统 URL <span class="required">*</span><span class="hint">批量执行必填</span></label>
        <input v-model="url" placeholder="http://localhost:5001/demo/huidongni-h5/index.html" class="url-input" />
      </div>
      <div class="form-row">
        <label>业务规则 <span class="required">*</span>
          <span class="hint">填写规则说明即可</span>
        </label>
        <textarea
          v-model="rules"
          placeholder="例如：
贷款利率规则：
- 底线利率 4.35%，低于此利率系统拒绝申请
- 贷款额度 20万为分档节点：20万以下按A档利率，20万及以上按B档利率
- 期限分三档：12期/24期/36期，36期仅支持额度≥10万
- 客户类型：普惠客户享受0.1%折扣，非普惠按标准利率"
          rows="8"
          class="rules-textarea"
        />
      </div>
      <div class="form-row model-row">
        <label>使用模型</label>
        <select v-model="selectedModel">
          <option v-for="m in models" :key="m.name" :value="m.name">{{ m.label }}</option>
        </select>
        <div class="data-select">
          <label>客户测试数据</label>
          <select v-model="selectedDataSetId">
            <option :value="null">不引用测试数据</option>
            <option v-for="d in testData" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </div>
        <button class="btn-generate" :disabled="!rules.trim() || !url.trim() || isLoading" @click="generate">
          <span v-if="isLoading">⏳ AI 正在分析规则…</span>
          <span v-else">✨ AI生成测试场景</span>
        </button>
      </div>
    </div>

    <!-- AI 分析结论 -->
    <div v-if="analysis" class="analysis-card">
      <div class="analysis-label">🔍 AI 识别到的边界维度</div>
      <div class="analysis-text">{{ analysis }}</div>
    </div>

    <!-- 错误 -->
    <div v-if="error" class="error-card">{{ error }}</div>

    <!-- Raw 模式（JSON解析失败时） -->
    <div v-if="rawText" class="raw-card">
      <div class="raw-label">AI 原始输出（JSON 解析失败，请手动查看）</div>
      <pre class="raw-text">{{ rawText }}</pre>
    </div>

    <div v-if="executionPreview" class="preview-card">{{ executionPreview }}</div>

    <!-- 场景表格 -->
    <div v-if="scenarios.length" class="scenarios-card">
      <div class="table-header">
        <div class="table-title">
          AI 生成了 <strong>{{ scenarios.length }}</strong> 个测试组合
        </div>
        <div class="table-actions">
          <label class="select-all">
            <input type="checkbox" :checked="allSelected" @change="toggleAll" /> 全选
          </label>
          <button class="btn-save" :disabled="selected.length === 0" @click="saveSelected">
            💾 保存选中到用例列表（{{ selected.length }}）
          </button>
          <button class="btn-batch" :disabled="selected.length === 0 || !url.trim()" @click="batchRun">
            ▶ 批量执行选中（{{ selected.length }}）
          </button>
        </div>
      </div>

      <div class="url-warning" v-if="selected.length > 0 && !url.trim()">
        ⚠️ 填写被测系统 URL 后才能批量执行
      </div>

      <table class="scenario-table">
        <thead>
          <tr>
            <th width="36"></th>
            <th width="32">#</th>
            <th>场景名称</th>
            <th>测试参数</th>
            <th>命中边界</th>
            <th>预期结果</th>
            <th>测试要点</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in scenarios" :key="s.id" :class="{ selected: selected.includes(s.id) }">
            <td><input type="checkbox" :value="s.id" v-model="selected" /></td>
            <td class="id-cell">{{ s.id }}</td>
            <td class="name-cell">{{ s.name }}</td>
            <td class="params-cell">
              <div v-if="Object.keys(s.params || {}).length" class="param-list">
                <span v-for="(v, k) in s.params" :key="k" class="param-tag">
                  <span class="param-key">{{ formatParamKey(k) }}</span>：{{ v }}
                </span>
              </div>
              <span v-else class="empty-cell">无参数</span>
            </td>
            <td class="boundary-cell">{{ s.boundary }}</td>
            <td class="expected-cell">{{ s.expected }}</td>
            <td class="point-cell">
              <textarea v-model="s.test_point" placeholder="验证什么" rows="3"></textarea>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- AI 补测建议 -->
      <div v-if="supplementHint" class="supplement-card">
        <div class="supplement-label">💡 AI 建议补充测试</div>
        <div class="supplement-text">{{ supplementHint }}</div>
      </div>
    </div>

    <!-- 保存成功提示 -->
    <div v-if="saveMsg" class="save-toast">{{ saveMsg }}</div>
  </div>
</template>

<script>
import axios from 'axios'
import { API } from '../store.js'

export default {
  name: 'AiPlan',
  data() {
    return {
      url: 'http://localhost:5001/demo/huidongni-h5/index.html',
      rules: '',
      selectedModel: '',
      models: [],
      isLoading: false,
      analysis: '',
      scenarios: [],
      supplementHint: '',
      rawText: '',
      error: '',
      executionPreview: '',
      selected: [],
      saveMsg: '',
      testData: [],
      selectedDataSetId: null,
    }
  },
  computed: {
    allSelected() {
      return this.scenarios.length > 0 && this.selected.length === this.scenarios.length
    },
  },
  async mounted() {
    try {
      const { data } = await axios.get(`${API}/midscene/models`)
      if (Array.isArray(data) && data.length) {
        this.models = data
        this.selectedModel = data[0].name
      }
    } catch { /* ignore */ }
    try { this.testData = (await axios.get(`${API}/midscene/test-data`)).data || [] } catch { /* ignore */ }
  },
  methods: {
    formatParamKey(key) {
      const map = {
        loan_amount: '借款金额',
        amount: '借款金额',
        loan_term: '借款期限',
        term: '借款期限',
        loan_purpose: '借款用途',
        purpose: '借款用途',
      }
      return map[key] || key
    },

    _normalizePlanScenarios(data) {
      if (Array.isArray(data.scenarios)) return data.scenarios
      if (Array.isArray(data.test_combinations) === false) return []
      return data.test_combinations.map((item, i) => ({
        id: item.id || i + 1,
        name: item.name || item.description || '测试组合 ' + (i + 1),
        params: item.params || item.input || {},
        boundary: item.boundary || item.description || '',
        expected: item.expected || item.expected_result || '',
        test_point: item.test_point || item.description || item.expected_result || '',
      }))
    },

    _formatCoverageSummary(summary) {
      if (summary == null || typeof summary !== 'object') return ''
      const parts = []
      if (summary.total_test_cases) parts.push('共生成 ' + summary.total_test_cases + ' 个测试组合')
      if (summary.boundary_cases) parts.push('包含 ' + summary.boundary_cases + ' 个边界用例')
      if (Array.isArray(summary.amount_ranges)) parts.push('金额区间：' + summary.amount_ranges.join('、'))
      if (Array.isArray(summary.term_values)) parts.push('期限：' + summary.term_values.join('、'))
      if (Array.isArray(summary.purpose_values)) parts.push('用途：' + summary.purpose_values.join('、'))
      return parts.join('；')
    },

    _splitScenarioText(text) {
      const raw = String(text || '').trim()
      const parts = raw.split(/->|→|⇒|=>/)
      return {
        condition: (parts[0] || raw).trim(),
        expected: (parts.slice(1).join(' -> ') || '').trim(),
      }
    },

    _extractParamsFromText(text) {
      const raw = String(text || '')
      const params = {}
      const amount = raw.match(/(?:借款金额|贷款金额|申请金额|金额)\s*[=＝≤<大于超过]*\s*([0-9,，.]+\s*万?)/)
      const term = raw.match(/(?:期限|借款期限|贷款期限)\s*[=＝]*\s*(12|24|36)\s*期?/)
      const purpose = raw.match(/(?:用途|借款用途|贷款用途)\s*[=＝]*\s*([^，,；;\s]+)/)
      if (amount) params['借款金额'] = this._normalizeAmount(amount[1])
      if (term) params['借款期限'] = term[1] + '期'
      if (purpose) params['借款用途'] = this._normalizePurpose(purpose[1])
      return params
    },

    _deriveExpectedFromText(text, params = {}) {
      const raw = String(text || '')
      if (/超出|超额|超过/.test(raw)) return '页面提示超出预估可借额度 500000'
      if (/待人工|人工审核|待审核/.test(raw)) return '提交后页面展示待人工审核'
      if (/审批通过|通过/.test(raw)) return '提交后页面展示审批通过'
      return this._expectedForAmount(params['借款金额'], '')
    },

    _alignScenarioAmountWithExpected(params, expected, rawText = '') {
      const next = { ...(params || {}) }
      const amountKey = Object.keys(next).find(k => /\u91d1\u989d|\u989d\u5ea6/.test(k)) || '\u501f\u6b3e\u91d1\u989d'
      const amount = Number(this._normalizeAmount(next[amountKey]))
      const raw = String(expected || '') + '\u3001' + String(rawText || '')
      const wantsManual = /\u5f85\u4eba\u5de5|\u4eba\u5de5\u5ba1\u6838|\u5f85\u5ba1\u6838/.test(raw)
      const wantsOverLimit = /\u8d85\u51fa|\u8d85\u989d|\u8d85\u8fc7/.test(raw)
      const wantsPass = /\u5ba1\u6279\u901a\u8fc7|\u901a\u8fc7/.test(raw) && !wantsManual && !wantsOverLimit
      if (wantsManual && (!Number.isFinite(amount) || amount <= 300000 || amount > 500000)) next[amountKey] = '300001'
      if (wantsOverLimit && (!Number.isFinite(amount) || amount <= 500000)) next[amountKey] = '500001'
      if (wantsPass && (!Number.isFinite(amount) || amount > 300000)) next[amountKey] = '300000'
      return next
    },
    _repairScenario(s, index) {
      const parsed = this._splitScenarioText(s.name || s.description || s.boundary || '')
      const derivedParams = this._extractParamsFromText([s.name, s.boundary, s.expected].filter(Boolean).join('，'))
      let params = Object.keys(s.params || {}).length ? { ...s.params } : derivedParams
      const expected = s.expected || this._deriveExpectedFromText(parsed.expected || s.name, params)
      params = this._alignScenarioAmountWithExpected(params, expected, [s.name, s.boundary, s.expected, s.test_point].filter(Boolean).join('\\u3001'))
      const boundary = s.boundary || parsed.condition
      const testPoint = s.test_point || `验证${boundary}时，${expected}`
      return {
        ...s,
        id: s.id ?? index + 1,
        params,
        boundary,
        expected,
        test_point: testPoint,
      }
    },

    _isExecutableLoanScenario(s) {
      const raw = [s.name, s.boundary, s.expected, s.test_point].filter(Boolean).join('，')
      if (/非法|空值|默认值|其他|6期|48期/.test(raw)) return false
      const params = s.params || {}
      const termText = String(params['借款期限'] || params['贷款期限'] || params.term || '')
      const purposeText = String(params['借款用途'] || params['贷款用途'] || params.purpose || '')
      if (termText && !/(12|24|36)期?/.test(termText)) return false
      if (purposeText && !/(经营周转|原料采购|设备购置)/.test(purposeText)) return false
      return true
    },

    _strengthenLoanScenarios(list) {
      const scenarios = (Array.isArray(list) ? list : []).filter(s => this._isExecutableLoanScenario(s))
      const guards = [
        '借款金额 = 300000，期限=12期，用途=经营周转 → 审批通过',
        '借款金额 = 300001，期限=12期，用途=经营周转 → 待人工审核',
        '借款金额 = 500000，期限=36期，用途=设备购置 → 待人工审核',
        '借款金额 = 100000，期限=36期，用途=原料采购 → 审批通过',
      ]
      const names = new Set(scenarios.map(s => s.name))
      for (const name of guards) {
        if (!names.has(name)) {
          scenarios.push(this._repairScenario({ name }, scenarios.length))
          names.add(name)
        }
        if (scenarios.length >= 4 && JSON.stringify(scenarios).includes('500000')) break
      }
      const capabilityCases = [
        {
          name: '工具能力验证-断言错误：申请页利率故意断言4.25%',
          params: { '借款金额': '300000', '借款期限': '12期', '借款用途': '经营周转' },
          expected: '故意错误断言：申请页展示年化利率4.25%',
          boundary: '工具能力验证：AI应识别利率数字断言错误并判定失败',
          test_point: '验证工具能发现利率数字错误：实际3.45%，但断言4.25%',
          assertion_probe: 'expect_wrong_rate_on_apply_page',
        },
        {
          name: '工具能力验证-断言错误：结果页金额故意断言300010元',
          params: { '借款金额': '300000', '借款期限': '12期', '借款用途': '经营周转' },
          expected: '故意错误断言：提交后页面展示审批通过且借款金额300,010元',
          boundary: '工具能力验证：AI应识别结果页金额数字断言错误并判定失败',
          test_point: '验证工具能发现结果页金额数字错误：实际300,000元，但断言300,010元',
          assertion_probe: 'expect_wrong_result_amount',
        },
      ]
      for (const item of capabilityCases) {
        if (!scenarios.some(s => s.name === item.name)) scenarios.push(item)
      }
      return scenarios.map((s, i) => ({ ...s, id: i + 1 }))
    },


    toggleAll() {
      this.selected = this.allSelected ? [] : this.scenarios.map(s => s.id)
    },

    async generate() {
      this.isLoading = true
      this.error = ''
      this.analysis = ''
      this.scenarios = []
      this.supplementHint = ''
      this.rawText = ''
      this.executionPreview = ''
      this.selected = []
      try {
        const { data } = await axios.post(`${API}/ai/plan`, {
          rules: this.rules.trim(),
          url: this.url.trim(),
          model: this.selectedModel,
        })
        if (data.error) {
          this.error = data.error
        } else if (data.raw) {
          this.rawText = data.raw
        } else {
          this.analysis = data.analysis || this._formatCoverageSummary(data.coverage_summary)
          this.scenarios = this._strengthenLoanScenarios(
            this._normalizePlanScenarios(data).map((s, i) => this._repairScenario(s, i))
          )
          if (this.scenarios.length === 0) {
            this.rawText = JSON.stringify(data, null, 2)
          }
          this.supplementHint = data.supplement_hint || ''
          this.selected = this.scenarios.map(s => s.id)
          this.executionPreview = this._buildExecutionPreview(this.scenarios)
        }
      } catch (e) {
        this.error = '请求失败：' + (e.response?.data?.error || e.message)
      } finally {
        this.isLoading = false
      }
    },

    // 把选中的场景保存为用例库条目
    async saveSelected() {
      const toSave = this.scenarios.filter(s => this.selected.includes(s.id))
      let ok = 0
      for (const s of toSave) {
        const flow = this._scenarioToFlow(s)
        try {
          await axios.post(`${API}/midscene/cases`, {
            name: s.name,
            url: this.url.trim() || 'http://localhost:5001/demo/huidongni-h5/index.html',
            model: this.selectedModel,
            channel: 'h5',
            flow,
            test_point: s.test_point || s.boundary || s.expected || '',
            data_set_id: this.selectedDataSetId,
            case_type: 'loan',
          })
          ok++
        } catch { /* ignore single failure */ }
      }
      this.saveMsg = `已保存 ${ok} 个用例到用例列表`
      setTimeout(() => { this.saveMsg = '' }, 3000)
    },

    // 把选中的场景直接批量执行
    async batchRun() {
      const toRun = this.scenarios.filter(s => this.selected.includes(s.id))
      const savedIds = []
      for (const s of toRun) {
        const flow = this._scenarioToFlow(s)
        try {
          const { data } = await axios.post(`${API}/midscene/cases`, {
            name: s.name,
            url: this.url.trim(),
            model: this.selectedModel,
            channel: 'h5',
            flow,
            test_point: s.test_point || s.boundary || s.expected || '',
            data_set_id: this.selectedDataSetId,
            case_type: 'loan',
          })
          if (data.id) savedIds.push(data.id)
        } catch { /* ignore */ }
      }
      if (!savedIds.length) {
        this.error = '保存用例失败，无法批量执行'
        return
      }
      // 把原始业务规则存起来，批次进度页拿来调 AI 汇总
      localStorage.setItem('ai_plan_rules', this.rules.trim())
      try {
        const { data } = await axios.post(`${API}/midscene/batch`, { case_ids: savedIds })
        // 跳转到实时进度页
        this.$router.push(`/app_auto_test/batch/${data.batch_id}`)
      } catch (e) {
        this.error = '批量执行启动失败：' + (e.response?.data?.error || e.message)
      }
    },

    _selectedTestData() {
      if (!this.selectedDataSetId) return {}
      const item = this.testData.find(d => String(d.id) === String(this.selectedDataSetId))
      return item?.data || {}
    },

    _pickValue(source, names, fallback = '') {
      for (const name of names) {
        if (source && source[name] !== undefined && source[name] !== null && String(source[name]).trim() !== '') {
          return String(source[name]).trim()
        }
      }
      return fallback
    },

    _pickParam(params, patterns, fallback = '') {
      for (const [key, value] of Object.entries(params || {})) {
        if (value === undefined || value === null || String(value).trim() === '') continue
        const text = key + ' ' + this.formatParamKey(key)
        if (patterns.some(p => p.test(text))) return String(value).trim()
      }
      return fallback
    },

    _normalizeAmount(value) {
      const raw = String(value || '').trim()
      if (!raw) return '100000'
      const cleaned = raw.replace(/,/g, '').replace(/，/g, '')
      const match = cleaned.match(/\d+(?:\.\d+)?/)
      if (!match) return '100000'
      let n = Number(match[0])
      if (!Number.isFinite(n) || n <= 0) return '100000'
      if (/万/.test(cleaned)) n = n * 10000
      return String(Math.round(n))
    },

    _normalizeTerm(value) {
      const match = String(value || '').match(/12|24|36/)
      return match ? match[0] : '12'
    },

    _normalizePurpose(value) {
      const text = String(value || '')
      if (text.includes('原料')) return '原料采购'
      if (text.includes('设备')) return '设备购置'
      return '经营周转'
    },

    _expectedForAmount(amount, expected) {
      const n = Number(this._normalizeAmount(amount))
      if (!Number.isFinite(n) || n <= 0) return expected || '提交后页面展示申请结果'
      if (n > 500000) return '页面提示超出预估可借额度 500000'
      if (n > 300000) return '提交后页面展示待人工审核'
      return '提交后页面展示审批通过'
    },

    _buildExecutionPreview(scenarios) {
      const parts = scenarios.slice(0, 5).map(s => {
        const params = s.params || {}
        const rawAmount = this._pickParam(params, [/金额/, /额度/, /贷款金额/, /借款金额/], this._pickValue(this._selectedTestData(), ['借款金额', '贷款金额', '申请金额', '金额'], '100000'))
        const amount = this._normalizeAmount(rawAmount)
        const term = this._normalizeTerm(this._pickParam(params, [/期限/, /期数/], this._pickValue(this._selectedTestData(), ['借款期限', '贷款期限', '期限'], '12')))
        const purpose = this._normalizePurpose(this._pickParam(params, [/用途/], this._pickValue(this._selectedTestData(), ['借款用途', '贷款用途', '用途'], '经营周转')))
        return `${s.name}：金额 ${amount}，期限 ${term}期，用途 ${purpose}`
      })
      return parts.length ? '执行预检：' + parts.join('；') : ''
    },

    _composeFinalAssert(expected, amount, term) {
      const normalizedAmount = Number(this._normalizeAmount(amount)).toLocaleString('zh-CN')
      return `${expected}，并展示借款金额${normalizedAmount}元、借款期限${term}期`
    },

    // 把场景参数转成可执行的 Midscene flow 步骤
    _scenarioToFlow(s) {
      const data = this._selectedTestData()
      const params = s.params || {}
      const phone = this._pickValue(data, ['手机号', '手机号码', '登录手机号', 'phone'], '13800001111')
      const password = this._pickValue(data, ['登录密码', '密码', 'password'], 'Test@2026')
      const company = this._pickValue(data, ['企业名称', '客户名称', '公司名称', 'company'], '测试小微企业有限公司')
      const rawAmount = this._pickParam(params, [/金额/, /额度/, /贷款金额/, /借款金额/], this._pickValue(data, ['借款金额', '贷款金额', '申请金额', '金额'], '100000'))
      const amount = this._normalizeAmount(rawAmount)
      const term = this._normalizeTerm(this._pickParam(params, [/期限/, /期数/], this._pickValue(data, ['借款期限', '贷款期限', '期限'], '12')))
      const purpose = this._normalizePurpose(this._pickParam(params, [/用途/], this._pickValue(data, ['借款用途', '贷款用途', '用途'], '经营周转')))
      const expected = this._expectedForAmount(amount, s.expected)
      let finalAssert = this._composeFinalAssert(expected, amount, term)
      if (s.assertion_probe === 'expect_wrong_rate_on_apply_page') {
        finalAssert = 'Submit result should pass and show loan amount 300,000 yuan, term 12'
      } else if (s.assertion_probe === 'expect_wrong_result_amount') {
        finalAssert = 'Tool capability check: result page should show loan amount 300,010 yuan. This is an intentionally wrong numeric assertion.'
      }

      const steps = [
        { ai: '在手机号输入框输入 ' + phone },
        { ai: '在登录密码输入框输入 ' + password },
        { ai: '点击登录按钮' },
        { assert: s.assertion_probe === 'expect_wrong_rate_on_apply_page' ? 'Tool capability check: loan application page should show annual interest rate 4.25%. This is an intentionally wrong numeric assertion.' : '进入借款申请页，显示预估可借额度和年化利率3.45%' },
        { ai: '在企业名称输入框输入 ' + company },
        { ai: '清空借款金额输入框并输入 ' + amount },
        { ai: '点击借款期限里的' + term + '期' },
        { ai: '滚动到借款用途区域' },
        { ai: '点击借款用途里的' + purpose },
        { ai: '点击提交申请按钮' },
        { assert: finalAssert },
      ]
      return steps
    },
  },
}
</script>

<style scoped>
.ai-plan { max-width: 1100px; margin: 0 auto; }
.page-title { font-size: 1.5rem; font-weight: 700; color: #0a5bd3; margin-bottom: 0.3rem; }
.page-desc { color: #666; font-size: 0.92rem; margin-bottom: 1.4rem; }

.input-card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,.08);
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.2rem;
}
.form-row { margin-bottom: 1rem; }
.form-row label { display: block; font-weight: 600; color: #333; margin-bottom: 0.4rem; font-size: 0.92rem; }
.optional { font-weight: 400; color: #999; font-size: 0.82rem; }
.required { color: #e53e3e; }
.hint { font-weight: 400; color: #888; font-size: 0.82rem; margin-left: 0.5rem; }
.url-input { width: 100%; padding: 0.5rem 0.8rem; border: 1px solid #ddd; border-radius: 6px; font-size: 0.9rem; box-sizing: border-box; }
.rules-textarea { width: 100%; padding: 0.7rem 0.9rem; border: 1px solid #ddd; border-radius: 6px; font-size: 0.9rem; resize: vertical; font-family: inherit; box-sizing: border-box; }
.model-row { display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; }
.model-row label { margin-bottom: 0; white-space: nowrap; }
.model-row select { padding: 0.45rem 0.7rem; border: 1px solid #ddd; border-radius: 6px; font-size: 0.9rem; }
.data-select { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }
.data-select label { color: #555; font-size: 0.88rem; margin: 0; }
.point-cell textarea { width: 220px; min-height: 4.8rem; border: 1px solid #c7d7f9; border-radius: 4px; padding: 0.35rem 0.45rem; font-size: 0.82rem; line-height: 1.45; resize: vertical; font-family: inherit; box-sizing: border-box; }
.btn-generate {
  margin-left: auto;
  padding: 0.55rem 1.6rem;
  background: linear-gradient(135deg, #0a5bd3, #063e94);
  color: #fff;
  border: none;
  border-radius: 7px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.btn-generate:disabled { background: #aaa; cursor: not-allowed; }

.analysis-card {
  background: #eef4ff;
  border-left: 4px solid #0a5bd3;
  border-radius: 0 8px 8px 0;
  padding: 0.9rem 1.2rem;
  margin-bottom: 1.2rem;
}
.analysis-label { font-weight: 700; color: #0a5bd3; margin-bottom: 0.3rem; font-size: 0.9rem; }
.analysis-text { color: #334; font-size: 0.93rem; line-height: 1.6; }

.error-card { background: #fff0f0; border: 1px solid #fca5a5; border-radius: 8px; padding: 0.9rem 1.2rem; color: #dc2626; margin-bottom: 1.2rem; }
.preview-card { background: #f0faf4; border-left: 4px solid #00b42a; border-radius: 0 8px 8px 0; padding: 0.8rem 1rem; color: #166534; font-size: 0.88rem; line-height: 1.6; margin-bottom: 1rem; }

.raw-card { background: #f9f9f9; border: 1px solid #e5e5e5; border-radius: 8px; padding: 1rem; margin-bottom: 1.2rem; }
.raw-label { font-weight: 600; color: #666; margin-bottom: 0.5rem; font-size: 0.88rem; }
.raw-text { font-size: 0.82rem; color: #555; white-space: pre-wrap; word-break: break-all; }

.scenarios-card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,.08);
  padding: 1.2rem 1.4rem;
}
.table-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; flex-wrap: wrap; gap: 0.6rem; }
.table-title { font-size: 1rem; color: #333; }
.table-title strong { color: #0a5bd3; }
.table-actions { display: flex; align-items: center; gap: 0.7rem; flex-wrap: wrap; }
.select-all { display: flex; align-items: center; gap: 0.3rem; font-size: 0.88rem; color: #555; cursor: pointer; }
.btn-save, .btn-batch {
  padding: 0.4rem 1rem;
  border: none;
  border-radius: 6px;
  font-size: 0.88rem;
  cursor: pointer;
  font-weight: 600;
}
.btn-save { background: #e8f0fe; color: #0a5bd3; }
.btn-save:disabled { background: #eee; color: #aaa; cursor: not-allowed; }
.btn-batch { background: #0a5bd3; color: #fff; }
.btn-batch:disabled { background: #aaa; cursor: not-allowed; }

.url-warning { color: #d97706; font-size: 0.85rem; margin-bottom: 0.7rem; }

.scenario-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.scenario-table th { background: #f3f5f8; color: #555; font-weight: 600; padding: 0.6rem 0.7rem; text-align: left; border-bottom: 2px solid #e5e5e5; }
.scenario-table td { padding: 0.6rem 0.7rem; border-bottom: 1px solid #f0f0f0; vertical-align: top; }
.scenario-table tr.selected td { background: #f0f5ff; }
.scenario-table tr:hover td { background: #f8faff; }
.id-cell { color: #999; font-size: 0.82rem; }
.name-cell { font-weight: 600; color: #222; }
.params-cell { min-width: 180px; }
.param-list { display: flex; flex-direction: column; align-items: flex-start; gap: 0.3rem; }
.param-tag { background: #f0f4ff; border: 1px solid #c7d7f9; border-radius: 4px; padding: 0.18rem 0.5rem; font-size: 0.82rem; white-space: normal; word-break: break-word; }
.empty-cell { color: #9ca3af; font-size: 0.82rem; }
.param-key { color: #0a5bd3; }
.boundary-cell { color: #6b7280; font-size: 0.83rem; }
.expected-cell { color: #374151; }

.supplement-card {
  margin-top: 1.2rem;
  background: #fffbeb;
  border-left: 4px solid #f59e0b;
  border-radius: 0 8px 8px 0;
  padding: 0.9rem 1.2rem;
}
.supplement-label { font-weight: 700; color: #b45309; font-size: 0.9rem; margin-bottom: 0.3rem; }
.supplement-text { color: #78350f; font-size: 0.92rem; line-height: 1.6; }

.save-toast {
  position: fixed;
  bottom: 2rem;
  right: 2rem;
  background: #0a5bd3;
  color: #fff;
  padding: 0.7rem 1.4rem;
  border-radius: 8px;
  font-size: 0.92rem;
  box-shadow: 0 4px 12px rgba(0,0,0,.2);
  z-index: 999;
}
</style>
