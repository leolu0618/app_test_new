<template>
  <div class="config-page">
    <div class="page-header">
      <h2>AI提示词设置</h2>
      <p class="sub">维护 AI生成测试场景和历史报告分析提示词。高频菜单巡检不再作为独立菜单，不保留对应默认提示词。</p>
    </div>

    <el-card class="card" shadow="never">
      <template #header><span class="card-title">AI提示词设置</span></template>
      <div v-if="!prompts.length" class="empty">暂无提示词配置</div>
      <div v-for="p in prompts" :key="p.key" class="prompt-block">
        <div class="prompt-title">{{ p.title }}<span>{{ p.key }}</span></div>
        <el-input v-model="promptDrafts[p.key]" type="textarea" :rows="8" />
        <div class="prompt-actions">
          <span v-if="p.updated_at">更新时间：{{ p.updated_at }}</span>
          <span v-else></span>
          <el-button size="small" type="primary" @click="savePrompt(p)">保存提示词</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { API } from '../store.js'

export default {
  name: 'ConfigCenter',
  data() {
    return { prompts: [], promptDrafts: {} }
  },
  methods: {
    isVisiblePrompt(p) {
      const text = String((p && (p.key + p.title)) || '')
      return !/高频菜单|菜单巡检|menu/i.test(text)
    },
    async loadAll() {
      const data = (await axios.get(API + '/midscene/prompts')).data || []
      this.prompts = data.filter(this.isVisiblePrompt)
      this.promptDrafts = Object.fromEntries(this.prompts.map(p => [p.key, p.content || '']))
    },
    async savePrompt(p) {
      const content = this.promptDrafts[p.key] || ''
      await axios.post(API + '/midscene/prompts', { key: p.key, title: p.title, content })
      this.$message.success(p.title + '已保存')
      await this.loadAll()
    },
  },
  mounted() { this.loadAll() },
}
</script>

<style scoped>
.config-page { max-width: 1100px; margin: auto; padding: 20px; }
.page-header h2 { margin-bottom: 4px; color: #0a5bd3; }
.sub { color: #8a94a6; font-size: 14px; }
.card { margin-top: 16px; border-radius: 12px; border: 1px solid #e8ecf2; }
.card-title { font-weight: 700; color: #1f2d3d; }
.prompt-block { border: 1px solid #edf1f7; border-radius: 10px; padding: 12px; margin-bottom: 14px; }
.prompt-title { font-weight: 700; margin-bottom: 8px; }
.prompt-title span { margin-left: 8px; color: #8a94a6; font-size: 12px; }
.prompt-actions { display: flex; align-items: center; justify-content: space-between; color: #98a2b3; font-size: 12px; margin-top: 8px; }
.empty { color: #98a2b3; padding: 24px 6px; text-align: center; }
</style>
