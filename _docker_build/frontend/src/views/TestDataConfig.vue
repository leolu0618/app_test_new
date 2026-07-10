<template>
  <div class="data-page">
    <div class="page-header">
      <h2>客户测试数据</h2>
      <p class="sub">按固定字段维护客户数据，一条客户数据保存后即可在 AI生成测试场景和用例执行中引用。</p>
    </div>

    <el-card class="card form-card" shadow="never">
      <template #header>
        <div class="card-hd">
          <span class="card-title">客户数据</span>
          <el-button class=manage-data-btn type=primary @click=resetForm>客户数据管理</el-button>
        </div>
      </template>
      <div class="notice">字段固定，不允许新增字段或修改字段名；字段可留空，空值导致执行失败由使用者自行负责。</div>
      <div class="form-grid">
        <label class="field"><span>环境</span><el-select v-model="form.env" placeholder="请选择环境"><el-option label="测试环境" value="测试环境" /><el-option label="准生产环境" value="准生产环境" /></el-select></label>
        <label class="field"><span>新一代客户编号</span><el-input v-model="form.customerNo" placeholder="请输入新一代客户编号" clearable /></label>
        <label class="field"><span>证件号码</span><el-input v-model="form.idNumber" placeholder="请输入证件号码" clearable /></label>
        <label class="field"><span>证件类型</span><el-select v-model="form.idType" placeholder="请选择证件类型"><el-option label="身份证" value="身份证" /><el-option label="护照" value="护照" /></el-select></label>
        <label class="field"><span>客户姓名</span><el-input v-model="form.customerName" placeholder="请输入客户姓名" clearable /></label>
        <label class="field"><span>客户银行卡号</span><el-input v-model="form.bankCardNo" placeholder="请输入客户银行卡号" clearable /></label>
        <label class="field"><span>客户手机号</span><el-input v-model="form.phone" placeholder="请输入客户手机号" clearable /></label>
        <label class="field"><span>银行卡开户机构</span><el-input v-model="form.bankOrg" placeholder="请输入银行卡开户机构" clearable /></label>
        <label class="field"><span>一级分行号</span><el-input v-model="form.branchNo" placeholder="请输入一级分行号" clearable /></label>
        <label class="field"><span>客户类型</span><el-input v-model="form.customerType" placeholder="请输入客户类型" clearable /></label>
        <label class="field"><span>出生年月日</span><el-input v-model="form.birthday" placeholder="如：1990-01-01" clearable /></label>
        <label class="field"><span>家庭地址</span><el-input v-model="form.homeAddress" placeholder="请输入家庭地址" clearable /></label>
        <label class="field"><span>学历</span><el-input v-model="form.education" placeholder="如：本科" clearable /></label>
        <label class="field"><span>工作单位</span><el-input v-model="form.workUnit" placeholder="请输入工作单位" clearable /></label>
        <label class="field"><span>备注</span><el-input v-model="form.remark" placeholder="备注" clearable /></label>
      </div>
      <div class="form-actions">
        <span class="hint">测试场景信息确认无误后，点击保存客户测试数据。</span>
        <el-button type="primary" :loading="saving" @click="saveForm">保存客户测试数据</el-button>
      </div>
    </el-card>

    <el-card class="card" shadow="never">
      <template #header><div class="card-hd"><span class="card-title">已保存客户数据 <em>{{ rows.length }}</em></span><el-button size="small" @click="loadRows">刷新</el-button></div></template>
      <div v-if="!rows.length" class="empty">暂无数据，填写上方表单后保存。</div>
      <div v-for="row in rows" :key="row.id" class="data-item">
        <div class="data-main">
          <div class="data-name">{{ row.name }}<span>{{ row.scene }}</span></div>
          <div class="kv">
            <span v-for="field in displayFields" :key="field.key">{{ field.label }}={{ row.data[field.key] || "未填" }}</span>
          </div>
        </div>
        <el-button size="small" type="primary" plain @click="editRow(row)">编辑</el-button>
        <el-button size="small" type="danger" plain @click="deleteRow(row)">删除</el-button>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import { API } from '../store.js'

const FIELDS = [{'key': 'env', 'label': '环境'}, {'key': 'customerNo', 'label': '新一代客户编号'}, {'key': 'idNumber', 'label': '证件号码'}, {'key': 'idType', 'label': '证件类型'}, {'key': 'customerName', 'label': '客户姓名'}, {'key': 'bankCardNo', 'label': '客户银行卡号'}, {'key': 'phone', 'label': '客户手机号'}, {'key': 'bankOrg', 'label': '银行卡开户机构'}, {'key': 'branchNo', 'label': '一级分行号'}, {'key': 'customerType', 'label': '客户类型'}, {'key': 'birthday', 'label': '出生年月日'}, {'key': 'homeAddress', 'label': '家庭地址'}, {'key': 'education', 'label': '学历'}, {'key': 'workUnit', 'label': '工作单位'}, {'key': 'remark', 'label': '备注'}]

export default {
  name: 'TestDataConfig',
  data() { return { fields: FIELDS, rows: [], form: this.emptyForm(), editingId: null, saving: false } },
  computed: { displayFields() { return this.fields.filter(f => f.key !== 'remark') } },
  methods: {
    emptyForm() { return Object.fromEntries(FIELDS.map(f => [f.key, ''])) },
    toLegacyData(form) {
      const data = { ...form }
      data['客户姓名'] = form.customerName || ''
      data['手机号码'] = form.phone || ''
      data['出生年月日'] = form.birthday || ''
      data['身份证号码'] = form.idNumber || ''
      data['家庭地址'] = form.homeAddress || ''
      data['学历'] = form.education || ''
      data['工作单位'] = form.workUnit || ''
      return data
    },
    fromData(data = {}) {
      const form = this.emptyForm()
      for (const f of FIELDS) form[f.key] = data[f.key] || ''
      form.customerName = form.customerName || data['客户姓名'] || ''
      form.phone = form.phone || data['手机号码'] || ''
      form.birthday = form.birthday || data['出生年月日'] || ''
      form.idNumber = form.idNumber || data['身份证号码'] || ''
      form.homeAddress = form.homeAddress || data['家庭地址'] || ''
      form.education = form.education || data['学历'] || ''
      form.workUnit = form.workUnit || data['工作单位'] || ''
      return form
    },
    rowName(form) { return (form.customerName || '未命名客户') + ' / ' + (form.phone || '未填手机号') },
    async loadRows() { this.rows = (await axios.get(API + '/midscene/test-data')).data || [] },
    resetForm() { this.form = this.emptyForm(); this.editingId = null },
    editRow(row) { this.form = this.fromData(row.data || {}); this.editingId = row.id },
    async saveForm() {
      this.saving = true
      try {
        const payload = { id: this.editingId, name: this.rowName(this.form), scene: '贷款申请', data: this.toLegacyData(this.form), remark: this.form.remark || '客户测试数据' }
        const res = await axios.post(API + '/midscene/test-data', payload)
        this.editingId = res.data.id
        this.$message.success('客户测试数据已保存')
        await this.loadRows()
      } catch (e) { this.$message.error(e.response?.data?.error || e.message) }
      finally { this.saving = false }
    },
    async deleteRow(row) { await axios.delete(API + '/midscene/test-data/' + row.id); this.$message.success('客户测试数据已删除'); if (this.editingId === row.id) this.resetForm(); await this.loadRows() },
  },
  mounted() { this.loadRows() },
}
</script>

<style scoped>
.data-page { max-width: 1180px; margin: auto; padding: 20px; }
.page-header h2 { margin-bottom: 4px; color: #0a5bd3; }
.sub { color: #8a94a6; font-size: 14px; }
.card { margin-top: 16px; border-radius: 12px; border: 1px solid #e8ecf2; }
.card-hd { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.manage-data-btn { background: rgb(0, 82, 204); border-color: rgb(0, 82, 204); color: white; font-size: 16px; font-weight: 700; padding: 10px 20px; min-height: 38px; box-shadow: 0 6px 14px rgba(0, 82, 204, 0.18); }
.manage-data-btn:hover, .manage-data-btn:focus { background: rgb(0, 63, 158); border-color: rgb(0, 63, 158); color: white; }
.card-title em { font-style: normal; color: #0a5bd3; background: #eaf1ff; border-radius: 10px; padding: 1px 9px; font-size: 13px; margin-left: 4px; }
.notice { border-left: 4px solid #0a5bd3; background: #f6faff; color: #475569; border-radius: 8px; padding: 10px 12px; font-size: 13px; line-height: 1.65; margin-bottom: 18px; }
.form-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px 18px; }
.field span { display: block; font-weight: 700; color: #344054; font-size: 13px; margin-bottom: 6px; }
.form-actions { display: flex; align-items: center; justify-content: center; gap: 14px; margin-top: 22px; border-top: 1px solid #edf1f7; padding-top: 18px; }
.hint { color: #667085; font-size: 14px; }
.empty { color: #98a2b3; padding: 24px 6px; text-align: center; }
.data-item { display: flex; align-items: center; gap: 10px; border: 1px solid #edf1f7; border-radius: 8px; padding: 12px; margin-bottom: 10px; background: #fff; }
.data-main { flex: 1; min-width: 0; }
.data-name { font-weight: 700; color: #1f2d3d; }
.data-name span { margin-left: 8px; color: #0a5bd3; background: #eaf1ff; padding: 1px 8px; border-radius: 10px; font-size: 12px; }
.kv { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; color: #475569; font-size: 13px; }
.kv span { background: #f6f8fb; border-radius: 6px; padding: 2px 8px; }
@media (max-width: 1000px) { .form-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) { .form-grid { grid-template-columns: 1fr; } .form-actions { align-items: stretch; flex-direction: column; } }
</style>
