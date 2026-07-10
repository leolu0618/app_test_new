<template>
  <div class="batch-progress">
    <div class="page-header">
      <h2 class="page-title">批量执行进度</h2>
      <p class="page-desc">实时跟踪每条用例的执行状态，完成后获取 AI 质量分析报告</p>
    </div>

    <!-- 进度卡片 -->
    <div class="progress-card" v-if="batch">
      <div class="progress-top">
        <div class="progress-stat">
          <span class="stat-num">{{ batch.done }}</span>
          <span class="stat-sep">/</span>
          <span class="stat-total">{{ batch.total }}</span>
          <span class="stat-label">已完成</span>
        </div>
        <div class="progress-stat">
          <span class="stat-num green">{{ passCount }}</span>
          <span class="stat-label">通过</span>
        </div>
        <div class="progress-stat">
          <span class="stat-num red">{{ failCount }}</span>
          <span class="stat-label">失败</span>
        </div>
        <div class="status-badge" :class="batch.status">
          <span v-if="batch.status === 'running'">⏳ 执行中…</span>
          <span v-else-if="batch.status === 'completed'">✅ 全部完成</span>
          <span v-else-if="batch.status === 'failed'">❌ 执行失败</span>
          <span v-else>{{ batch.status }}</span>
        </div>
      </div>

      <!-- 进度条 -->
      <div class="bar-wrap">
        <div class="bar-track">
          <div class="bar-fill" :style="{ width: progressPct + '%' }"></div>
        </div>
        <span class="bar-pct">{{ progressPct }}%</span>
      </div>

      <!-- 当前执行 -->
      <div class="current-running" v-if="batch.status === 'running' && batch.current">
        <span class="running-dot"></span>
        正在执行：<strong>{{ batch.current }}</strong>
      </div>
      <div class="batch-error" v-if="batch.status === 'failed' && batch.error">
        {{ batch.error }}
      </div>
    </div>

    <!-- 每条结果列表 -->
    <div class="results-card" v-if="batch && batch.results && batch.results.length">
      <div class="results-title">用例执行明细</div>
      <div
        v-for="(r, i) in batch.results"
        :key="i"
        class="result-row"
        :class="r.status === 'completed' ? 'pass' : 'fail'"
      >
        <span class="result-icon">{{ r.status === 'completed' ? '✅' : '❌' }}</span>
        <span class="result-name">{{ r.name }}</span>
        <span class="result-status">{{ r.status === 'completed' ? '通过' : '失败' }}</span>
        <button class="btn-report" v-if="r.report_id" @click="viewReport(r.report_id)">看报告</button>
      </div>
    </div>

    <!-- AI 聚合分析（批次完成后显示） -->
    <div v-if="batch && batch.status === 'completed'" class="summary-section">
      <div class="summary-header">
        <div class="summary-title">AI 质量分析报告<span v-if="summary && summary.generated_at" class="summary-time">{{ summary.cached ? '已缓存' : '新生成' }}：{{ summary.generated_at }}</span></div>
        <button class="btn-ai-summary" :disabled="summaryLoading" @click="fetchSummary(!!summary)">
          <span v-if="summaryLoading">⏳ AI 正在分析…</span>
          <span v-else-if="summary">重新生成</span>
          <span v-else>🤖 获取 AI 补测建议</span>
        </button>
      </div>

      <div v-if="summaryError" class="error-card">{{ summaryError }}</div>
      <div v-else-if="!summary && !summaryLoading" class="empty-summary">
        执行已完成。首次进入会自动生成；刷新会优先读取已生成结果，只有点击重新生成才会再次调用模型。
      </div>

      <div v-if="summary" class="summary-body">
        <!-- 总结 -->
        <div class="summary-block">
          <div class="block-label">📊 执行总结</div>
          <div class="block-text">{{ summary.summary }}</div>
        </div>

        <!-- 失败分析 -->
        <div class="summary-block" v-if="summary.fail_analysis && summary.fail_count > 0">
          <div class="block-label">🔍 失败分析</div>
          <div class="block-text">{{ summary.fail_analysis }}</div>
        </div>

        <!-- 补测建议 -->
        <div class="supplement-block" v-if="summary.supplement_cases && summary.supplement_cases.length">
          <div class="block-label">💡 AI 建议补充测试（引用规则原文）</div>
          <div
            v-for="(sc, i) in summary.supplement_cases"
            :key="i"
            class="supplement-case"
          >
            <div class="sc-header">
              <span class="sc-num">补{{ i + 1 }}</span>
              <span class="sc-name">{{ sc.name }}</span>
            </div>
            <div class="sc-rationale">{{ sc.rationale }}</div>
            <div class="sc-params">
              <span v-for="(v, k) in sc.params" :key="k" class="param-tag">
                <span class="param-key">{{ k }}</span>：{{ v }}
              </span>
            </div>
            <div class="sc-expected">预期：{{ sc.expected }}</div>
          </div>
        </div>

        <!-- raw 降级 -->
        <div v-if="summary.raw" class="raw-card">
          <div class="raw-label">AI 原始输出（JSON 解析失败）</div>
          <pre class="raw-text">{{ summary.raw }}</pre>
        </div>
      </div>
    </div>

    <!-- 底部操作 -->
    <div class="bottom-actions">
      <button class="btn-history" @click="$router.push('/app_auto_test/history')">查看历史报告</button>
      <button class="btn-back" @click="$router.push(backTarget)">{{ backLabel }}</button>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { API } from '../store.js'

export default {
  name: 'BatchProgress',
  data() {
    return {
      batch: null,
      pollTimer: null,
      summaryLoading: false,
      summary: null,
      summaryError: '',
    }
  },
  computed: {
    progressPct() {
      if (!this.batch || !this.batch.total) return 0
      return Math.round((this.batch.done / this.batch.total) * 100)
    },
    passCount() {
      if (!this.batch || !Array.isArray(this.batch.results)) return this.batch?.passed || 0
      return this.batch.results.filter(r => r.status === 'completed').length
    },
    failCount() {
      if (!this.batch || !Array.isArray(this.batch.results)) return 0
      return this.batch.results.filter(r => r.status && r.status !== 'running' && r.status !== 'pending' && r.status !== 'completed').length
    },
    isMenuBatch() {
      return this.$route.query.source === 'menu'
    },
    backTarget() {
      return this.isMenuBatch ? '/app_auto_test/menu' : '/app_auto_test/plan'
    },
    backLabel() {
      return this.isMenuBatch ? '返回用例列表' : '返回 AI生成测试场景'
    },
  },
  async mounted() {
    await this.poll()
    if (this.batch && this.batch.status === 'running') {
      this.pollTimer = setInterval(this.poll, 2000)
    }
  },
  beforeUnmount() {
    clearInterval(this.pollTimer)
  },
  methods: {
    async poll() {
      const batchId = this.$route.params.batchId
      try {
        const { data } = await axios.get(`${API}/midscene/batch/${batchId}`)
        this.batch = data
        if (data.status === "completed") {
          if (!this.summary) {
            if (!this.summaryLoading) {
              if (!this.summaryError) this.fetchSummary(false)
            }
          }
        }
        if (data.status !== 'running') {
          clearInterval(this.pollTimer)
          this.pollTimer = null
        }
      } catch { /* ignore */ }
    },

    viewReport(reportId) {
      this.$router.push({ name: 'MidsceneReport', params: { id: reportId } })
    },

    async enrichResults(results) {
      const enriched = []
      for (const r of results) {
        const item = { ...r }
        if (r.report_id) {
          try {
            const { data } = await axios.get(`${API}/midscene/status/${r.report_id}`)
            const steps = data.steps || []
            const failed = steps.find(s => s.ok === false)
            if (failed) {
              item.failed_step = failed.text || ''
              item.failure_reason = failed.aiReason || failed.reason || failed.judge || ''
            }
          } catch { /* ignore report detail failure */ }
        }
        enriched.push(item)
      }
      return enriched
    },

    async fetchSummary(force = false) {
      this.summaryLoading = true
      this.summaryError = ''
      const rules = localStorage.getItem('ai_plan_rules') || ''
      const results = await this.enrichResults((this.batch && this.batch.results) || [])
      try {
        const { data } = await axios.post(`${API}/ai/summary`, {
          batch_id: this.$route.params.batchId,
          rules,
          results,
          force,
        })
        if (data.error) {
          this.summaryError = data.error
        } else {
          this.summary = data
        }
      } catch (e) {
        this.summaryError = '请求失败：' + (e.response?.data?.error || e.message)
      } finally {
        this.summaryLoading = false
      }
    },
  },
}
</script>

<style scoped>
.batch-progress { max-width: 960px; margin: 0 auto; }
.page-header { margin-bottom: 1.4rem; }
.page-title { font-size: 1.5rem; font-weight: 700; color: #0a5bd3; margin-bottom: 0.3rem; }
.page-desc { color: #666; font-size: 0.92rem; }

/* 进度卡片 */
.progress-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,.08);
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.2rem;
}
.progress-top {
  display: flex;
  align-items: center;
  gap: 2rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}
.progress-stat { display: flex; align-items: baseline; gap: 0.25rem; }
.stat-num { font-size: 2rem; font-weight: 700; color: #0a5bd3; }
.stat-num.green { color: #00b42a; }
.stat-num.red { color: #f5424c; }
.stat-sep { font-size: 1.4rem; color: #aaa; }
.stat-total { font-size: 1.2rem; color: #666; }
.stat-label { font-size: 0.85rem; color: #888; margin-left: 0.2rem; }
.status-badge { margin-left: auto; padding: 0.35rem 1rem; border-radius: 20px; font-size: 0.9rem; font-weight: 600; }
.status-badge.running { background: #fff7e6; color: #d46b08; }
.status-badge.completed { background: #e6fff0; color: #00703a; }
.status-badge.failed { background: #fff0f0; color: #cf1322; }

.bar-wrap { display: flex; align-items: center; gap: 0.8rem; }
.bar-track { flex: 1; height: 10px; background: #f0f2f5; border-radius: 5px; overflow: hidden; }
.bar-fill { height: 100%; background: linear-gradient(90deg, #0a5bd3, #00b42a); border-radius: 5px; transition: width 0.4s ease; }
.bar-pct { font-size: 0.88rem; color: #555; min-width: 36px; text-align: right; }

.current-running {
  margin-top: 0.8rem;
  font-size: 0.9rem;
  color: #666;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.running-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #0a5bd3;
  animation: pulse 1.2s infinite;
  flex-shrink: 0;
}
.batch-error { margin-top: 0.8rem; color: #cf1322; background: #fff1f0; border: 1px solid #ffa39e; border-radius: 6px; padding: 0.65rem 0.8rem; font-size: 0.88rem; }
@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(0.7); }
}

/* 结果列表 */
.results-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,.08);
  padding: 1.2rem 1.4rem;
  margin-bottom: 1.2rem;
}
.results-title { font-weight: 700; color: #333; margin-bottom: 0.8rem; font-size: 0.95rem; }
.result-row {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  padding: 0.55rem 0.7rem;
  border-radius: 6px;
  margin-bottom: 0.4rem;
  border-left: 3px solid transparent;
}
.result-row.pass { background: #f0faf4; border-left-color: #00b42a; }
.result-row.fail { background: #fff4f4; border-left-color: #f5424c; }
.result-icon { font-size: 1rem; }
.result-name { flex: 1; font-size: 0.9rem; color: #222; font-weight: 500; }
.result-status { font-size: 0.82rem; color: #888; }
.btn-report {
  padding: 0.2rem 0.7rem;
  background: #eef3ff;
  color: #0a5bd3;
  border: none;
  border-radius: 4px;
  font-size: 0.8rem;
  cursor: pointer;
  font-weight: 600;
}
.btn-report:hover { background: #dce8ff; }

/* AI 总结 */
.summary-section {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,.08);
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.2rem;
}
.summary-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.2rem;
  flex-wrap: wrap;
  gap: 0.6rem;
}
.summary-title { font-size: 1.05rem; font-weight: 700; color: #0a5bd3; display: flex; align-items: center; gap: 0.7rem; flex-wrap: wrap; }
.summary-time { color: #667085; font-size: 0.78rem; font-weight: 500; }
.btn-ai-summary {
  padding: 0.5rem 1.4rem;
  background: linear-gradient(135deg, #0a5bd3, #063e94);
  color: #fff;
  border: none;
  border-radius: 7px;
  font-size: 0.92rem;
  font-weight: 600;
  cursor: pointer;
}
.btn-ai-summary:disabled { background: #aaa; cursor: not-allowed; }

.error-card { background: #fff0f0; border: 1px solid #fca5a5; border-radius: 8px; padding: 0.8rem 1rem; color: #dc2626; margin-bottom: 1rem; }
.empty-summary { background: #f8faff; border: 1px dashed #b7ccff; border-radius: 8px; padding: 0.9rem 1rem; color: #475467; font-size: 0.9rem; line-height: 1.6; }

.summary-body { display: flex; flex-direction: column; gap: 1rem; }
.summary-block {
  background: #f8faff;
  border-left: 3px solid #0a5bd3;
  border-radius: 0 8px 8px 0;
  padding: 0.9rem 1.1rem;
}
.block-label { font-weight: 700; color: #0a5bd3; font-size: 0.88rem; margin-bottom: 0.4rem; }
.block-text { color: #333; font-size: 0.93rem; line-height: 1.65; }

.supplement-block { }
.supplement-block > .block-label { font-weight: 700; color: #b45309; font-size: 0.88rem; margin-bottom: 0.7rem; }
.supplement-case {
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 8px;
  padding: 0.9rem 1.1rem;
  margin-bottom: 0.7rem;
}
.sc-header { display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.4rem; }
.sc-num {
  background: #f59e0b;
  color: #fff;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0.1rem 0.5rem;
  border-radius: 10px;
}
.sc-name { font-weight: 700; color: #222; font-size: 0.93rem; }
.sc-rationale { color: #92400e; font-size: 0.88rem; line-height: 1.6; margin-bottom: 0.5rem; font-style: italic; }
.sc-params { display: flex; flex-wrap: wrap; gap: 0.3rem; margin-bottom: 0.4rem; }
.param-tag { background: #fef3c7; border: 1px solid #fcd34d; border-radius: 4px; padding: 0.12rem 0.5rem; font-size: 0.82rem; }
.param-key { color: #b45309; }
.sc-expected { font-size: 0.85rem; color: #555; }

.raw-card { background: #f9f9f9; border: 1px solid #e5e5e5; border-radius: 8px; padding: 1rem; }
.raw-label { font-weight: 600; color: #666; margin-bottom: 0.5rem; font-size: 0.88rem; }
.raw-text { font-size: 0.82rem; color: #555; white-space: pre-wrap; word-break: break-all; }

/* 底部操作 */
.bottom-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 0.5rem;
}
.btn-history, .btn-back {
  padding: 0.5rem 1.2rem;
  border: none;
  border-radius: 7px;
  font-size: 0.9rem;
  cursor: pointer;
  font-weight: 600;
}
.btn-history { background: #e8f0fe; color: #0a5bd3; }
.btn-back { background: #f3f4f6; color: #444; }
.btn-history:hover { background: #d0e2ff; }
.btn-back:hover { background: #e5e7eb; }
</style>
