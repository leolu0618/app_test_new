<template>
  <div class="page">
    <div class="page-header">
      <h2>历史报告</h2>
      <p class="sub">查看每次测试执行后的记录、回放报告和 AI 质量分析。</p>
    </div>

    <el-card class="card" shadow="never">
      <template #header>
        <div class="card-hd">
          <span class="card-title">历史记录 <em>{{ history.length }}</em></span>
          <el-button size="small" @click="load">刷新</el-button>
        </div>
      </template>

      <div v-if="!history.length" class="empty">还没有执行记录。</div>

      <div v-for="h in pagedHistory" :key="h.report_id" class="item"
        :class="{ ok: h.status==='completed', bad: h.status==='failed', run: h.status==='running' }">
        <el-tag size="small" :type="statusTagType(h.status)" effect="light">{{ statusLabels[h.status] || h.status }}</el-tag>
        <div class="item-main">
          <div class="item-name">{{ h.name }}</div>
          <div class="item-meta">
            <span class="chip pass">{{ h.steps_ok }}/{{ h.steps_total }} 步通过</span>
            <span class="time">{{ h.created_at }}</span>
          </div>
        </div>
        <el-button size="small" type="primary" plain @click="report(h.report_id)">看报告</el-button>
      </div>

      <div v-if="history.length > pageSize" class="pager">
        <el-pagination v-model:current-page="page" :page-size="pageSize"
          :total="history.length" layout="total, prev, pager, next" background small />
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { API, statusLabels, statusTagType } from '../store'

export default {
  name: 'HistoryView',
  data() { return { history: [], statusLabels, page: 1, pageSize: 8 } },
  computed: {
    pagedHistory() {
      const s = (this.page - 1) * this.pageSize
      return this.history.slice(s, s + this.pageSize)
    },
  },
  methods: {
    statusTagType,
    async load() {
      try {
        this.history = (await axios.get(`${API}/midscene/history?limit=100`)).data || []
        const maxPage = Math.max(1, Math.ceil(this.history.length / this.pageSize))
        if (this.page > maxPage) this.page = maxPage
      } catch { /* ignore */ }
    },
    report(id) { if (id) this.$router.push({ name: 'MidsceneReport', params: { id } }) },
  },
  mounted() { this.load() },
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
  border: 1px solid #eef1f5; border-left: 3px solid #d8dde6; background: #fff; transition: all 0.15s;
}
.item:hover { box-shadow: 0 2px 10px rgba(10,91,211,0.06); }
.item.ok { border-left-color: #00b42a; }
.item.bad { border-left-color: #f5424c; }
.item.run { border-left-color: #ff9f1a; }
.item-main { flex: 1; min-width: 0; }
.item-name { font-weight: 600; font-size: 15px; color: #1f2d3d; }
.item-meta { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
.chip { font-size: 12px; border-radius: 6px; padding: 1px 8px; }
.chip.pass { color: #0a7a48; background: #e7f8ef; }
.time { font-size: 12px; color: #aab2c0; }
.pager { display: flex; justify-content: flex-end; margin-top: 14px; }
</style>
