<template>
  <div class="case-create">
    <div class="page-header">
      <h2>创建测试案例</h2>
      <router-link to="/cases" class="btn">返回列表</router-link>
    </div>

    <div class="case-form-container">
      <form @submit.prevent="handleSubmit">
        <div class="form-row">
          <div class="form-group">
            <label>案例名称 <span class="required">*</span></label>
            <input type="text" v-model="caseForm.name" placeholder="请输入案例名称" required />
          </div>
          <div class="form-group">
            <label>优先级 <span class="required">*</span></label>
            <select v-model="caseForm.priority" required>
              <option value="高">高</option>
              <option value="中">中</option>
              <option value="低">低</option>
            </select>
          </div>
          <div class="form-group">
            <label>创建人 <span class="required">*</span></label>
            <input type="text" v-model="caseForm.creator" placeholder="请输入创建人" required />
          </div>
        </div>

        <div class="form-group">
          <label>前置条件</label>
          <textarea v-model="caseForm.precondition" placeholder="请输入前置条件" rows="3"></textarea>
        </div>

        <div class="form-group">
          <label>测试步骤 <span class="required">*</span></label>
          <div class="rich-text-editor">
            <textarea ref="stepsTextarea" v-model="caseForm.steps" placeholder="请输入测试步骤" rows="6" required></textarea>
            <div class="editor-toolbar">
              <button type="button" @click="insertText('stepsTextarea', '**', '**')">粗体</button>
              <button type="button" @click="insertText('stepsTextarea', '*', '*')">斜体</button>
              <button type="button" @click="insertText('stepsTextarea', '`', '`')">代码</button>
              <button type="button" @click="insertText('stepsTextarea', '\n- ', '')">列表</button>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label>预期结果 <span class="required">*</span></label>
          <div class="rich-text-editor">
            <textarea ref="resultTextarea" v-model="caseForm.expectedResult" placeholder="请输入预期结果" rows="6"
              required></textarea>
            <div class="editor-toolbar">
              <button type="button" @click="insertText('resultTextarea', '**', '**')">粗体</button>
              <button type="button" @click="insertText('resultTextarea', '*', '*')">斜体</button>
              <button type="button" @click="insertText('resultTextarea', '`', '`')">代码</button>
              <button type="button" @click="insertText('resultTextarea', '\n- ', '')">列表</button>
            </div>
          </div>
        </div>

        <!-- 脚本生成区域 -->
        <div class="form-section">
          <h3>测试脚本生成</h3>
          <div class="script-generation">
            <p>基于测试步骤自动生成测试脚本</p>
            <button type="button" class="btn btn-secondary" @click="generateScript" :disabled="isGenerating">
              {{ isGenerating ? '生成中...' : 'AI生成脚本' }}
            </button>

            <div v-if="generationStatus" class="generation-status">
              <div class="status-message">{{ generationStatus.message }}</div>
              <div class="progress-bar">
                <div class="progress-fill" :style="{ width: generationStatus.progress + '%' }"></div>
              </div>
            </div>

            <div v-if="generatedScript" class="generated-script">
              <h4>生成的脚本</h4>
              <pre>{{ generatedScript.content }}</pre>
            </div>
          </div>
        </div>

        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="isGenerating || !generatedScript">保存</button>
          <button type="button" class="btn" @click="resetForm">重置</button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'CaseCreate',
  data() {
    return {
      caseForm: {
        name: '',
        priority: '中',
        creator: '',
        precondition: '',
        steps: '',
        expectedResult: ''
      },
      isGenerating: false,
      generationStatus: null,
      generatedScript: null,
      generationTaskId: null,
      progressInterval: null
    }
  },
  beforeDestroy() {
    // 清除进度轮询定时器
    if (this.progressInterval) {
      clearInterval(this.progressInterval)
    }
  },
  methods: {
    // 提交保存案例和脚本
    async handleSubmit() {
      try {
        // 1. 保存案例信息到cases_msg表
        const caseRes = await axios.post('http://localhost:5001/cases/full', {
          name: this.caseForm.name,
          query_content: this.caseForm.steps, // 测试步骤作为query_content
          priority: this.caseForm.priority,
          creator: this.caseForm.creator,
          precondition: this.caseForm.precondition,
          expectedResult: this.caseForm.expectedResult
        })

        const caseId = caseRes.data.case_id || caseRes.data.id

        // 2. 保存生成的脚本到scripts表
        const scriptName = `${this.caseForm.name}_${new Date().getTime()}`
        await axios.post('http://localhost:5001/scripts', {
          script_name: scriptName,
          script_content: this.generatedScript.content,
          case_id: caseId,
          case_name: this.caseForm.name,
          priority: this.caseForm.priority,
          creator: this.caseForm.creator
        })

        this.$message && this.$message.success('案例和脚本保存成功！')
        this.$router.push('/cases')
      } catch (error) {
        console.error('保存失败:', error)
        this.$message && this.$message.error('保存失败：' + (error.response?.data?.error || error.message))
      }
    },

    // 重置表单
    resetForm() {
      this.caseForm = {
        name: '',
        priority: '中',
        creator: '',
        precondition: '',
        steps: '',
        expectedResult: ''
      }
      this.generatedScript = null
      this.generationStatus = null
      this.generationTaskId = null
      if (this.progressInterval) {
        clearInterval(this.progressInterval)
        this.progressInterval = null
      }
    },

    // 富文本插入功能（修复版）
    // insertText(refName, prefix, suffix) {
    //   const textarea = this.$refs[refName]
    //   if (!textarea) return

    //   const start = textarea.selectionStart
    //   const end = textarea.selectionEnd
    //   const text = textarea.value

    //   // 插入前缀和后缀
    //   const newValue =
    //     text.substring(0, start) +
    //     prefix +
    //     text.substring(start, end) +
    //     suffix +
    //     text.substring(end)

    //   textarea.value = newValue

    //   // 调整光标位置
    //   textarea.selectionStart = start + prefix.length
    //   textarea.selectionEnd = end + prefix.length
    //   textarea.focus()
    // },

    // 修复后：同时更新Vue的响应式数据
    insertText(refName, prefix, suffix) {
      const textarea = this.$refs[refName]
      if (!textarea) return

      const start = textarea.selectionStart
      const end = textarea.selectionEnd

      // 从Vue的响应式数据中获取当前值
      let currentText = ''
      if (refName === 'stepsTextarea') {
        currentText = this.caseForm.steps
      } else if (refName === 'resultTextarea') {
        currentText = this.caseForm.expectedResult
      }

      const newValue =
        currentText.substring(0, start) +
        prefix +
        currentText.substring(start, end) +
        suffix +
        currentText.substring(end)

      // 同时更新Vue的数据，这样v-model就同步了
      if (refName === 'stepsTextarea') {
        this.caseForm.steps = newValue
      } else if (refName === 'resultTextarea') {
        this.caseForm.expectedResult = newValue
      }

      // 调整光标位置
      this.$nextTick(() => {
        textarea.focus()
        textarea.selectionStart = start + prefix.length
        textarea.selectionEnd = end + prefix.length
      })
    },

    // 调用后端生成脚本
    // async generateScript() {
    //   // 表单校验
    //   if (!this.caseForm.steps.trim()) {
    //     this.$message && this.$message.warning('请先填写测试步骤！')
    //     return
    //   }

    //   this.isGenerating = true
    //   this.generationStatus = {
    //     message: '提交生成请求...',
    //     progress: 0
    //   }

    //   try {
    //     // 1. 提交生成脚本请求
    //     const res = await axios.post('http://localhost:5001/generate-script', {
    //       steps: this.caseForm.steps,
    //       precondition: this.caseForm.precondition,
    //       expectedResult: this.caseForm.expectedResult,
    //       caseName: this.caseForm.name
    //     })

    //     this.generationTaskId = res.data.task_id
    //     this.generationStatus.message = 'AI分析测试步骤中...'

    //     // 2. 轮询获取生成进度
    //     this.progressInterval = setInterval(async () => {
    //       try {
    //         const statusRes = await axios.get(`http://localhost:5001/script-generation-status/${this.generationTaskId}`)
    //         const status = statusRes.data

    //         this.generationStatus = {
    //           message: status.message,
    //           progress: status.progress
    //         }

    //         // 生成完成
    //         if (status.status === 'completed' && status.script_content) {
    //           clearInterval(this.progressInterval)
    //           this.progressInterval = null
    //           this.isGenerating = false
    //           this.generationStatus = null

    //           // 保存生成的脚本
    //           this.generatedScript = {
    //             content: status.script_content,
    //             id: `script_${Date.now()}`,
    //             status: '待执行',
    //             createdAt: new Date().toISOString()
    //           }

    //           this.$message && this.$message.success('脚本生成成功！')
    //         }

    //         // 生成失败
    //         if (status.status === 'failed') {
    //           clearInterval(this.progressInterval)
    //           this.progressInterval = null
    //           this.isGenerating = false
    //           this.generationStatus = null
    //           this.$message && this.$message.error('脚本生成失败：' + status.message)
    //         }
    //       } catch (err) {
    //         console.error('获取生成状态失败:', err)
    //       }
    //     }, 1000)

    //   } catch (error) {
    //     console.error('提交生成请求失败:', error)
    //     this.isGenerating = false
    //     this.generationStatus = null
    //     this.$message && this.$message.error('提交生成请求失败：' + error.message)
    //   }
    // }

    async generateScript() {
      // 1. 前端校验（保留）
      const steps = this.caseForm.steps.trim()
      if (!steps) {
        this.$message && this.$message.warning('测试步骤不能为空，请填写具体的测试步骤！')
        return
      }

      // 2. 构造请求参数（明确所有字段）
      const requestData = {
        steps: steps,
        precondition: this.caseForm.precondition.trim(),
        expectedResult: this.caseForm.expectedResult.trim(),
        caseName: this.caseForm.name.trim() || '未命名案例'
      }

      // 调试：打印要发送的参数
      console.log('准备发送的请求参数：', requestData)

      this.isGenerating = true
      this.generationStatus = {
        message: '提交生成请求...',
        progress: 0
      }

      try {
        // 3. 发送请求（手动指定JSON序列化）
        const res = await axios.post(
          'http://localhost:5001/generate-script',
          requestData,  // 手动序列化，避免特殊字符问题
          // {
          //   headers: {
          //     'Content-Type': 'application/json;charset=utf-8',
          //     // 确保编码正确
          //     'Accept': 'application/json'
          //   }
          // }
        )

        // 后续逻辑不变
        this.generationTaskId = res.data.task_id
        this.generationStatus.message = 'AI分析测试步骤中...'

        this.progressInterval = setInterval(async () => {
          try {
            const statusRes = await axios.get(`http://localhost:5001/script-generation-status/${this.generationTaskId}`)
            const status = statusRes.data

            this.generationStatus = {
              message: status.message,
              progress: status.progress
            }

            if (status.status === 'completed' && status.script_content) {
              clearInterval(this.progressInterval)
              this.progressInterval = null
              this.isGenerating = false
              this.generationStatus = null

              this.generatedScript = {
                content: status.script_content,
                id: `script_${Date.now()}`,
                status: '待执行',
                createdAt: new Date().toISOString()
              }

              this.$message && this.$message.success('脚本生成成功！')
            }

            if (status.status === 'failed') {
              clearInterval(this.progressInterval)
              this.progressInterval = null
              this.isGenerating = false
              this.generationStatus = null
              this.$message && this.$message.error('脚本生成失败：' + status.message)
            }
          } catch (err) {
            console.error('获取生成状态失败:', err)
          }
        }, 1000)

      } catch (error) {
        console.error('提交生成请求失败:', error)
        this.isGenerating = false
        this.generationStatus = null
        const errorMsg = error.response?.data?.error || `请求失败：${error.message}`
        this.$message && this.$message.error(errorMsg)
      }
    },

  }
}
</script>

<style scoped>
/* 样式部分保持不变，无需修改 */
.case-create {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.page-header h2 {
  font-size: 1.75rem;
  color: #333;
  margin: 0;
}

.btn {
  display: inline-block;
  padding: 0.5rem 1rem;
  background-color: #f8f9fa;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
  text-decoration: none;
  color: #333;
  font-size: 0.9rem;
}

.btn-primary {
  background-color: #007bff;
  color: white;
  border-color: #007bff;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
  border-color: #6c757d;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.case-form-container {
  background-color: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #333;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  box-sizing: border-box;
}

.required {
  color: #dc3545;
}

.rich-text-editor {
  position: relative;
}

.editor-toolbar {
  margin-top: 0.5rem;
  display: flex;
  gap: 0.5rem;
}

.editor-toolbar button {
  padding: 0.25rem 0.5rem;
  border: 1px solid #ddd;
  background-color: #f8f9fa;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.875rem;
}

.editor-toolbar button:hover {
  background-color: #e9ecef;
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
}

.form-section {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid #eee;
}

.form-section h3 {
  margin-bottom: 1rem;
  color: #333;
  margin-top: 0;
}

.script-generation {
  background-color: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.script-generation p {
  margin-bottom: 1rem;
  color: #666;
  margin-top: 0;
}

.generation-status {
  margin-top: 1.5rem;
  padding: 1rem;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #e9ecef;
}

.status-message {
  margin-bottom: 0.75rem;
  font-size: 0.9rem;
  color: #333;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background-color: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background-color: #2196F3;
  transition: width 0.3s ease;
}

.generated-script {
  margin-top: 1.5rem;
  padding: 1rem;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #e9ecef;
}

.generated-script h4 {
  margin-bottom: 0.75rem;
  color: #333;
  font-size: 1rem;
  margin-top: 0;
}

.generated-script pre {
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: 4px;
  border: 1px solid #e9ecef;
  font-family: 'Courier New', Courier, monospace;
  font-size: 0.875rem;
  line-height: 1.4;
  white-space: pre-wrap;
  word-wrap: break-word;
  max-height: 300px;
  overflow-y: auto;
  margin: 0;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .case-form-container {
    padding: 1rem;
  }

  .form-actions {
    flex-direction: column;
  }

  .form-actions button {
    width: 100%;
  }

  .script-generation {
    padding: 1rem;
  }

  .generated-script pre {
    max-height: 200px;
  }
}
</style>