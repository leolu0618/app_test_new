<template>
  <div class="report-view">
    <div class="bar">
      <el-button size="small" @click="goBack">← 返回</el-button>
      <span class="title">测试报告（截图回放）</span>
      <el-button size="small" type="primary" @click="download">导出报告</el-button>
    </div>
    <iframe :src="src" class="frame"></iframe>
  </div>
</template>

<script>
// 站内报告查看页：全屏 iframe 加载后端自包含 HTML 报告，避免 window.open 被浏览器拦弹窗
const API = `http://${window.location.hostname}:5001`
export default {
  name: 'ReportView',
  computed: {
    src() {
      return `${API}/midscene-report/${this.$route.params.id}`
    }
  },
  methods: {
    goBack() {
      if (window.history.length > 1) this.$router.back()
      else this.$router.push('/midscene')
    },
    download() {
      const a = document.createElement('a')
      a.href = this.src + '?download=1'
      a.click()
    }
  }
}
</script>

<style scoped>
.report-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 140px);
}
.bar {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 0 14px;
}
.bar .title {
  font-weight: 600;
  font-size: 16px;
}
.frame {
  flex: 1;
  width: 100%;
  border: 1px solid #dee0e3;
  border-radius: 8px;
}
</style>
