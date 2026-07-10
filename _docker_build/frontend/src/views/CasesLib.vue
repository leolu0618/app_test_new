<template>
  <div class="page">
    <div class="page-header">
      <h2>用例列表</h2>
      <p class="sub">保存的自然语言用例；勾选可批量回归，出通过率汇总。</p>
    </div>

    <el-card class="card" shadow="never">
      <template #header>
        <div class="card-hd">
          <span class="card-title">用例列表 <em>{{ cases.length }}</em></span>
          <el-button size="small" type="primary"
            :loading="batchRunning" :disabled="!selected.length"
            @click="runBatch">批量执行选中（{{ selected.length }}）</el-button>
        </div>
      </template>

      <div v-if="!cases.length" class="empty">还没有用例。去「执行测试」跑一条后点"保存为用例"。</div>

      <div v-for="c in pagedCases" :key="c.id" class="item" :class="{ sel: selected.includes(c.id) }">
        <el-checkbox v-model="selected" :label="c.id"><span></span></el-checkbox>
        <div class="item-main" @click="load(c)">
          <div class="item-name">{{ c.name }}</div>
          <div class="item-meta">
            <span class="chip">{{ c.channel || 'h5' }}</span>
            <span class="chip step">{{ c.flow.length }} 步</span>
            <span class="time">{{ c.created_at }}</span>
          </div>
        </div>
        <div class="item-actions">
          <el-button size="small" type="primary" plain @click="load(c)">载入执行</el-button>
          <el-button size="small" type="danger" plain @click="del(c.id)">删除</el-button>
        </div>
      </div>

      <div v-if="cases.length > pageSize" class="pager">
        <el-pagination v-model:current-page="casePage" :page-size="pageSize"
          :total="cases.length" layout="total, prev, pager, next" background small />
      </div>
    </el-card>

    <el-card class="card" shadow="never" v-if="batch">
      <template #header>
        <div class="card-hd">
          <span class="card-title">批量执行结果</span>
          <el-tag :type="batch.status==='completed' ? 'success' : 'warning'" effect="light">
            {{ batch.status==='completed' ? `完成 · 通过 ${batch.passed}/${batch.total}` : `执行中 ${batch.done}/${batch.total}` }}
          </el-tag>
        </div>
      </template>
      <el-progress v-if="batch.total" :percentage="Math.round(batch.done / batch.total * 100)"
        :status="batch.status==='completed' ? (batch.passed===batch.total ? 'success' : 'warning') : ''"
        style="margin-bottom: 14px" />
      <div v-if="batch.status!=='completed' && batch.current" class="item running-item">
        <el-tag size="small" type="warning" effect="light">⏳ 正在</el-tag>
        <span class="item-name">{{ batch.current }}</span>
      </div>
      <div v-for="(r,i) in batch.results" :key="i" class="item" :class="{ ok: r.status==='completed', bad: r.status!=='completed' }">
        <el-tag size="small" :type="r.status==='completed' ? 'success' : 'danger'" effect="light">
          {{ r.status==='completed' ? '通过' : '失败' }}
        </el-tag>
        <span class="item-name flex1">{{ r.name }}</span>
        <el-button size="small" type="primary" plain @click="report(r.report_id)">看报告</el-button>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { API, store } from '../store'

export default {
  name: 'CasesLib',
  data() {
    return { cases: [], selected: [], batch: null, batchRunning: false, batchPolling: null, casePage: 1, pageSize: 8 }
  },
  computed: {
    pagedCases() {
      const s = (this.casePage - 1) * this.pageSize
      return this.cases.slice(s, s + this.pageSize)
    },
  },
  methods: {
    async loadCases() {
      try {
        this.cases = (await axios.get(`${API}/midscene/cases`)).data || []
        const maxPage = Math.max(1, Math.ceil(this.cases.length / this.pageSize))
        if (this.casePage > maxPage) this.casePage = maxPage
      } catch { /* ignore */ }
    },
    load(c) { store.pendingCase = c; this.$router.push('/app_auto_test') },
    async del(id) {
      await axios.delete(`${API}/midscene/cases/${id}`)
      this.selected = this.selected.filter(x => x !== id)
      this.loadCases()
    },
    async runBatch() {
      if (!this.selected.length) return
      this.batchRunning = true; this.batch = null
      try {
        const { data } = await axios.post(`${API}/midscene/batch`, { case_ids: this.selected })
        this.pollBatch(data.batch_id)
      } catch (e) {
        this.batchRunning = false
        this.$message.error('批量启动失败：' + (e.response?.data?.error || e.message))
      }
    },
    pollBatch(batchId) {
      if (this.batchPolling) clearInterval(this.batchPolling)
      this.batchPolling = setInterval(async () => {
        try {
          const { data } = await axios.get(`${API}/midscene/batch/${batchId}`)
          this.batch = data
          if (data.status === 'completed') {
            clearInterval(this.batchPolling); this.batchRunning = false
            this.$message.success(`批量完成：通过 ${data.passed}/${data.total}`)
          }
        } catch (err) { console.error('批次轮询', err) }
      }, 3000)
    },
    report(id) { if (id) this.$router.push({ name: 'MidsceneReport', params: { id } }) },
  },
  mounted() { this.loadCases() },
  beforeUnmount() { if (this.batchPolling) clearInterval(this.batchPolling) },
}
</script>

<style scoped>
.page { max-width: 1100px; margin: auto; padding: 20px; }
.page-header h2 { margin-bottom: 4px; }
.page-header .sub { color: #8a94a6; font-size: 14px; }
.card { margin-top: 16px; border-radius: 12px; border: 1px solid #e8ecf2; }
.card-hd { display: flex; align-items: center; justify-content: space-between; }
.card-title { font-weight: 600; font-size: 15px; }
.card-title em { font-style: normal; color: #0a5bd3; background: #eaf1ff; border-radius: 10px; padding: 1px 9px; font-size: 13px; margin-left: 4px; }
.empty { color: #98a2b3; padding: 24px 6px; text-align: center; }

.item {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 14px; margin: 8px 0; border-radius: 10px;
  border: 1px solid #eef1f5; background: #fff; transition: all 0.15s;
}
.item:hover { border-color: #cdd8ea; box-shadow: 0 2px 10px rgba(10,91,211,0.06); }
.item.sel { background: #f3f8ff; border-color: #9cc0f5; }
.item.ok { border-left: 3px solid #00b42a; }
.item.bad { border-left: 3px solid #f5424c; }
.running-item { background: #fff7e6; border-color: #ffd591; }

.item-main { flex: 1; min-width: 0; cursor: pointer; }
.item-name { font-weight: 600; font-size: 15px; color: #1f2d3d; }
.item-name.flex1 { flex: 1; }
.item-meta { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
.chip { font-size: 12px; color: #5b6b84; background: #f0f3f8; border-radius: 6px; padding: 1px 8px; }
.chip.step { color: #0a5bd3; background: #eaf1ff; }
.time { font-size: 12px; color: #aab2c0; }
.item-actions { display: flex; gap: 6px; flex-shrink: 0; }
.pager { display: flex; justify-content: flex-end; margin-top: 14px; }
</style>
