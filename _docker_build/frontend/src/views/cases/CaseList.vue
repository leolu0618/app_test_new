<template>
  <div class="case-list">
    <!-- 页面头部 -->
    <div class="page-header">
      <h2>测试案例管理</h2>
      <el-button type="primary" @click="goToCreateCase">
        AI+测试案例创建
      </el-button>
    </div>

    <!-- 搜索栏 -->
    <div class="search-container">
      <div class="search-row">
        <el-input v-model="searchKeyword" placeholder="请输入关键词搜索" class="search-input" @keyup.enter="loadCases" />
        <el-button type="primary" @click="loadCases">搜索</el-button>
      </div>
    </div>

    <!-- 表格 -->
    <div class="case-table-container">
      <el-table v-loading="loading" :data="cases" border style="width: 100%" empty-text="No Data">
        <el-table-column prop="case_id" label="案例ID" width="120" />
        <el-table-column prop="name" label="案例名称" min-width="150" />

        <!-- 优先级（Vue3 正确写法） -->
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <span class="priority-tag">
              {{ row.priority }}
            </span>
          </template>
        </el-table-column>

        <el-table-column prop="creator" label="创建人" width="90" />
        <el-table-column prop="created_at" label="创建时间" width="160" />

        <el-table-column label="当前关联脚本" width="210">
          <template #default="{ row }">
            <el-link v-if="row.currentScript" type="primary" @click="goToScriptDetail(row.currentScript.id)">
              {{ row.currentScript.script_name }}
            </el-link>
            <span v-else>无</span>
          </template>
        </el-table-column>

        <el-table-column label="当前测试报告" width="180">
          <template #default="{ row }">
            <el-link v-if="row.currentReport" type="primary" @click="goToReportDetail(row.currentReport.id)">
              {{ row.currentReport.report_id }}
            </el-link>
            <span v-else>无</span>
          </template>
        </el-table-column>

        <!-- 操作列 -->
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="goToCaseDetail(row)">
              查看
            </el-button>

            <el-button type="danger" size="small" @click="deleteCase(row.case_id)" style="margin-left: 6px;">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination @current-change="handleCurrentChange" @size-change="handleSizeChange" :current-page="currentPage"
        :page-sizes="[10, 20, 50, 100]" :page-size="pageSize" layout="total, sizes, prev, pager, next" :total="total" />
    </div>
  </div>
</template>

<script>
import axios from "axios"

export default {
  name: "CaseList",
  data() {
    return {
      cases: [],
      loading: false,
      currentPage: 1,
      pageSize: 10,
      total: 0,
      searchKeyword: ""
    }
  },

  mounted() {
    this.loadCases()
  },

  methods: {
    async loadCases() {
      this.loading = true
      try {
        const response = await axios.get(
          "http://localhost:5001/cases",
          {
            params: {
              page: this.currentPage,
              limit: this.pageSize,
              search: this.searchKeyword
            }
          }
        )
        console.log("response的值为：", response)
        this.cases = response.data.items || []
        this.total = response.data.total || 0
      } catch (error) {
        console.error(error)
        this.$message.error("加载案例失败")
      } finally {
        this.loading = false
      }
    },

    goToScriptDetail(id) {
      this.$router.push(`/scripts/${id}`)
    },

    goToReportDetail(id) {
      this.$router.push(`/reports/${id}`)
    },

    handleCurrentChange(val) {
      this.currentPage = val
      this.loadCases()
    },

    handleSizeChange(val) {
      this.pageSize = val
      this.loadCases()
    },

    goToCreateCase() {
      this.$router.push("/cases/create")
    },

    goToCaseDetail(row) {
      this.$router.push(`/cases/${row.case_id}`)
    },

    async deleteCase(caseId) {
      try {
        await this.$confirm("确定要删除这个测试案例吗？", "提示", {
          confirmButtonText: "确定",
          cancelButtonText: "取消",
          type: "warning"
        })

        await axios.delete(
          `http://localhost:5001/cases/${caseId}`
        )

        this.$message.success("删除成功")
        this.loadCases()
      } catch (error) {
        if (error !== "cancel") {
          this.$message.error("删除失败")
        }
      }
    }
  }
}
</script>

<style scoped>
.case-list {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.search-row {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.priority-tag {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 10px;
  background: #eef2ff;
  color: #333;
  font-size: 13px;
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
}
</style>