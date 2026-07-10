<template>
  <div class="case-detail">
    <div class="page-header">
      <h2>{{ caseInfo.name || '案例详情' }}</h2>
      <div class="header-actions">
        <router-link to="/cases" class="btn">返回列表</router-link>
        <el-button :type="buttonType" :loading="isExecuting" :disabled="isExecuting" @click="executeCase">
          {{ buttonText }}
        </el-button>
      </div>
    </div>

    <div class="detail-content">
      <div class="info-section">
        <h3>基本信息</h3>
        <div class="info-grid">
          <div class="info-item">
            <label>案例名称:</label>
            <span>{{ caseInfo.name }}</span>
          </div>
          <div class="info-item">
            <label>优先级:</label>
            <span :class="'priority-' + caseInfo.priority">
              {{ caseInfo.priority }}
            </span>
          </div>
          <div class="info-item">
            <label>创建人:</label>
            <span>{{ caseInfo.creator }}</span>
          </div>
          <div class="info-item">
            <label>创建时间:</label>
            <span>{{ formatDate(caseInfo.createdAt) }}</span>
          </div>
        </div>
      </div>

      <div class="info-section">
        <h3>测试内容</h3>
        <div class="content-grid">
          <div class="content-item">
            <label>前置条件:</label>
            <div class="content-value">{{ caseInfo.precondition || '无' }}</div>
          </div>
          <div class="content-item">
            <label>测试步骤:</label>
            <div class="content-value">{{ caseInfo.steps || '无' }}</div>
          </div>
          <div class="content-item">
            <label>预期结果:</label>
            <div class="content-value">{{ caseInfo.expectedResult || '无' }}</div>
          </div>
        </div>
      </div>

      <div class="info-section">
        <h3>关联脚本</h3>
        <div class="association-section">
          <div v-if="caseInfo.currentScript" class="current-association">
            <h4>当前脚本</h4>
            <div class="association-item">
              <span class="association-name">脚本ID: {{ caseInfo.currentScript.scriptId }}</span>
              <span class="association-status">{{ caseInfo.currentScript.status }}</span>
              <button @click="executeScript(caseInfo.currentScript.scriptId)" class="btn btn-small btn-primary">
                执行脚本
              </button>
            </div>
          </div>

          <div v-if="caseInfo.historyScripts && caseInfo.historyScripts.length > 0" class="history-section">
            <h4>历史脚本</h4>
            <div v-for="script in caseInfo.historyScripts" :key="script.id" class="history-item">
              <span class="association-name">脚本ID: {{ script.scriptId }}</span>
              <span class="association-status">{{ script.status }}</span>
              <button @click="executeScript(script.scriptId)" class="btn btn-small btn-outline">
                执行脚本
              </button>
            </div>
          </div>

          <div v-if="!caseInfo.currentScript && (!caseInfo.historyScripts || caseInfo.historyScripts.length === 0)">
            <p>暂无关联脚本</p>
          </div>
        </div>
      </div>

      <div class="info-section">
        <h3>执行报告</h3>
        <div class="association-section">
          <div v-if="caseInfo.currentReport" class="current-association">
            <h4>最新报告</h4>
            <div class="association-item">
              <span class="association-name">报告ID: {{ caseInfo.currentReport.id }}</span>
              <span class="association-status">{{ caseInfo.currentReport.status }}</span>
              <span class="association-time">{{ formatDate(caseInfo.currentReport.executedAt) }}</span>
              <router-link :to="`/reports/${caseInfo.currentReport.id}`" class="btn btn-small btn-secondary">
                查看报告
              </router-link>
            </div>
          </div>

          <div v-if="caseInfo.historyReports && caseInfo.historyReports.length > 0" class="history-section">
            <h4>历史报告</h4>
            <div v-for="report in caseInfo.historyReports" :key="report.id" class="history-item">
              <span class="association-name">报告ID: {{ report.id }}</span>
              <span class="association-status">{{ report.status }}</span>
              <span class="association-time">{{ formatDate(report.executedAt) }}</span>
              <router-link :to="`/reports/${report.id}`" class="btn btn-small btn-outline">
                查看报告
              </router-link>
            </div>
          </div>

          <div v-if="!caseInfo.currentReport && (!caseInfo.historyReports || caseInfo.historyReports.length === 0)">
            <p>暂无执行报告</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CaseDetail',
  data() {
    return {
      caseInfo: {},
      caseDetail: null,
      isExecuting: false,
      executeStatus: null, // null | running | completed | failed
      pollTimer: null,
      priorityLabels: {
        high: '高',
        medium: '中',
        low: '低'
      }
    };
  },
  props: ['id'],
  mounted() {
    this.loadCaseDetail();
  },
  computed: {
    buttonText() {
      if (this.isExecuting) return "执行中..."
      if (this.executeStatus === "completed") return "已完成"
      if (this.executeStatus === "failed") return "执行失败"
      return "执行测试案例"
    },
    buttonType() {
      if (this.executeStatus === "completed") return "success"
      if (this.executeStatus === "failed") return "danger"
      return "primary"
    }
  },
  methods: {

    async loadCaseDetail() {
      const caseId = this.$route.params.id

      if (!caseId) {
        console.error("caseId 不存在")
        return
      }

      try {
        const response = await fetch(
          `http://localhost:5001/cases/${caseId}`
        )

        const data = await response.json()

        if (response.ok) {
          this.caseInfo = data   // 🔥 改这里
        } else {
          console.error("加载失败:", data.error)
        }
      } catch (error) {
        console.error(error)
      }
    },

    async executeCase() {
      const caseId = this.$route.params.id

      if (!caseId) {
        this.$message.error("caseId 不存在")
        return
      }

      this.isExecuting = true
      this.executeStatus = "running"

      try {
        const response = await fetch(
          `http://localhost:5001/cases/${caseId}/execute`,
          { method: 'POST' }
        )

        const data = await response.json()

        if (response.ok) {
          this.$message.success("执行已启动")
          this.startPolling()
        } else {
          this.$message.error(data.error)
          this.isExecuting = false
          this.executeStatus = null
        }

      } catch (error) {
        this.$message.error(error.message)
        this.isExecuting = false
        this.executeStatus = null
      }
    },

    startPolling() {
      this.pollTimer = setInterval(async () => {

        await this.loadCaseDetail()

        if (this.caseInfo && this.caseInfo.currentReport) {

          const status = this.caseInfo.currentReport.status

          if (status === "completed") {
            clearInterval(this.pollTimer)
            this.isExecuting = false
            this.executeStatus = "completed"
            this.$message.success("执行完成")
          }

          if (status === "failed") {
            clearInterval(this.pollTimer)
            this.isExecuting = false
            this.executeStatus = "failed"
            this.$message.error("执行失败")
          }

        }

      }, 3000)
    },

    async executeScript(scriptId) {
      try {
        const response = await fetch(
          `http://localhost:5001/scripts/${scriptId}/execute`,
          { method: 'POST' }
        )

        const data = await response.json()

        if (response.ok) {
          alert("脚本已开始执行")
        } else {
          alert("执行失败: " + data.error)
        }
      } catch (err) {
        alert("执行失败: " + err.message)
      }
    },

    formatDate(dateString) {
      if (!dateString) return '未知';
      const date = new Date(dateString);
      return date.toLocaleString('zh-CN');
    }
  }
};
</script>

<style scoped>
.case-detail {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.detail-content {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.info-section {
  margin-bottom: 30px;
}

.info-section h3 {
  margin-bottom: 15px;
  color: #333;
  border-bottom: 2px solid #f0f0f0;
  padding-bottom: 5px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #555;
}

.content-grid {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.content-item {
  display: flex;
  flex-direction: column;
}

.content-item label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #555;
}

.content-value {
  background: #f8f9fa;
  padding: 10px;
  border-radius: 4px;
  white-space: pre-wrap;
}

.priority-high {
  color: #d32f2f;
  font-weight: 500;
}

.priority-medium {
  color: #f57c00;
  font-weight: 500;
}

.priority-low {
  color: #388e3c;
  font-weight: 500;
}

.association-section {
  padding: 10px 0;
}

.association-item,
.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
  margin-bottom: 10px;
}

.association-name {
  flex: 1;
  color: #333;
}

.association-status {
  color: #666;
  font-size: 0.9em;
}

.association-time {
  color: #999;
  font-size: 0.9em;
}

.history-section {
  margin-top: 15px;
}
</style>