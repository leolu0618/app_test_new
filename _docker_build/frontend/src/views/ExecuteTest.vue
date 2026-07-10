<template>
    <div class="execute-test">

        <div class="page-header">
            <h2>AI+测试案例创建</h2>
        </div>

        <el-card class="execute-container">

            <el-form label-width="100px">

                <!-- 案例名称 -->
                <el-form-item label="案例名称">
                    <el-input v-model="caseName" placeholder="请输入案例名称" />
                </el-form-item>

                <!-- 测试步骤 -->
                <el-form-item label="测试步骤">

                    <div class="label-row">

                        <input type="file" ref="fileInput" accept=".docx,.xlsx,.xls" style="display:none"
                            @change="handleFileUpload" />

                        <el-button size="small" icon="Upload" @click="triggerFileUpload">
                            导入Excel案例
                        </el-button>

                    </div>

                    <el-input type="textarea" :rows="10" v-model="queryInput" :placeholder="placeholderText" />

                </el-form-item>

                <!-- 执行按钮 -->
                <el-form-item>

                    <el-button type="primary" :loading="isExecuting" :disabled="!caseName.trim()" @click="executeTest">

                        {{ isExecuting ? '执行中...' : 'AI+执行' }}

                    </el-button>

                </el-form-item>

            </el-form>

            <!-- 执行日志 -->
            <div v-if="executionResult" class="result-section">

                <h3>执行日志</h3>

                <pre ref="logContainer" class="result-output">
{{ executionResult }}
            </pre>

            </div>

            <!-- 状态 -->
            <div v-if="executionStatus" class="status-section">

                <h3>执行状态</h3>

                <div class="status-content">

                    <span class="status-label">状态:</span>

                    <el-tag :type="statusTagType(executionStatus.status)" effect="dark">

                        {{ statusLabels[executionStatus.status] }}

                    </el-tag>

                </div>

            </div>

        </el-card>


        <!-- 执行失败弹窗 -->
        <el-dialog v-model="showErrorModal" title="测试执行失败" width="480px" center>

            <div class="error-message">

                ⚠ {{ errorMessage }}

            </div>

            <template #footer>

                <el-button type="success" @click="startAISelfHealing">
                    启动AI自愈
                </el-button>

                <el-button type="primary" @click="manualDebug">
                    手动排查问题
                </el-button>

            </template>

        </el-dialog>

    </div>
</template>


<script>

import mammoth from 'mammoth'
import * as XLSX from 'xlsx'

export default {

    data() {

        return {

            caseName: '',
            queryInput: '',

            isExecuting: false,

            executionResult: '',

            executionStatus: null,

            showErrorModal: false,

            errorMessage: '',

            statusPolling: null,

            statusLabels: {
                running: '执行中',
                completed: '已完成',
                failed: '失败'
            },

            placeholderText: `例如：
1. 如果有弹窗关闭
2. 点击 未登录
3. 点击 登录
4. 输入 手机号
5. 输入 密码
6. 点击 登录
7. 找到 系统设置
8. 点击 退出登录
9. 点击 确认退出`

        }

    },

    methods: {

        statusTagType(status) {

            if (status === 'running') return 'warning'
            if (status === 'completed') return 'success'
            if (status === 'failed') return 'danger'

            return ''

        },

        triggerFileUpload() {

            this.$refs.fileInput.click()

        },

        async handleFileUpload(event) {

            const file = event.target.files[0]

            if (!file) return

            const name = file.name.toLowerCase()

            if (name.endsWith('.docx')) {

                const buffer = await file.arrayBuffer()

                const result = await mammoth.extractRawText({ arrayBuffer: buffer })

                this.queryInput = result.value

            }

            else if (name.endsWith('.xlsx') || name.endsWith('.xls')) {

                const buffer = await file.arrayBuffer()

                const workbook = XLSX.read(buffer)

                const sheet = workbook.Sheets[workbook.SheetNames[0]]

                const json = XLSX.utils.sheet_to_json(sheet)

                const key = Object.keys(json[0])[0]

                this.queryInput = json.map(i => i[key]).join('\n')

            }

        },

        async executeTest() {

            if (!this.caseName.trim() || !this.queryInput.trim()) {

                this.$message.warning('请填写完整信息')

                return

            }

            this.isExecuting = true

            this.executionResult = '>>> 初始化环境...\n'

            this.executionStatus = { status: 'running' }

            try {

                const response = await fetch('http://localhost:5001/execute', {

                    method: 'POST',

                    headers: { 'Content-Type': 'application/json' },

                    body: JSON.stringify({

                        query: this.queryInput,

                        script_name: this.caseName

                    })

                })

                const data = await response.json()

                console.log("data的值为：", data)

                if (response.ok) {

                    this.checkExecutionStatus(data.task_id)

                }

            } catch (e) {

                this.executionResult += '网络错误:' + e.message

                this.isExecuting = false

            }

        },

        checkExecutionStatus(taskId) {

            if (this.statusPolling) clearInterval(this.statusPolling)

            this.statusPolling = setInterval(async () => {

                try {

                    const res = await fetch(`http://localhost:5001/execute/status/${taskId}`)

                    const data = await res.json()

                    console.log("data的值为：", data)

                    console.log("status=", data.status)

                    if (!res.ok) return

                    this.executionStatus = data

                    if (data.result) {

                        this.executionResult = data.result

                        this.$nextTick(() => {

                            const c = this.$refs.logContainer

                            if (c) c.scrollTop = c.scrollHeight

                        })

                    }

                    const status = (data.status || '').toLowerCase()

                    if (status !== 'running') {

                        clearInterval(this.statusPolling)

                        this.isExecuting = false

                        if (status === 'completed') {

                            this.executionResult += '\n\n✅ 测试成功'

                        } else {

                            this.executionResult += '\n\n❌ 测试失败'

                            this.errorMessage = data.error || data.result || '测试执行失败'

                            this.showErrorModal = true

                        }

                    }

                } catch (err) {

                    console.error("轮询错误", err)

                }

            }, 1000)

        },

        async startAISelfHealing() {

            this.showErrorModal = false

            this.executionResult += '\n🤖 AI自愈启动...\n'

            const response = await fetch('http://localhost:5001/execute', {

                method: 'POST',

                headers: { 'Content-Type': 'application/json' },

                body: JSON.stringify({

                    query: this.queryInput,

                    script_name: this.caseName,

                    ai_healing: true

                })

            })

            const data = await response.json()

            this.checkExecutionStatus(data.task_id)

        },

        manualDebug() {

            this.showErrorModal = false

            this.executionResult += '\n请手动排查脚本'

        }

    },

    beforeUnmount() {

        if (this.statusPolling) clearInterval(this.statusPolling)

    }

}

</script>


<style scoped>
.execute-test {
    max-width: 1100px;
    margin: auto;
    padding: 20px;
}

.execute-container {
    margin-top: 20px;
}

.label-row {
    margin-bottom: 10px;
    display: flex;
    justify-content: flex-end;
}

.result-section {
    margin-top: 30px;
}

.result-output {
    background: #1e1e1e;
    color: #eee;
    padding: 15px;
    border-radius: 6px;
    max-height: 400px;
    overflow: auto;
    font-family: monospace;
}

.status-section {
    margin-top: 20px;
}

.status-content {
    display: flex;
    align-items: center;
    gap: 10px;
}

.status-label {
    font-weight: bold;
}

.error-message {
    font-size: 14px;
    color: #e6a23c;
    display: flex;
    align-items: center;
    gap: 8px;
}
</style>