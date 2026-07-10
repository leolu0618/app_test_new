import { reactive } from 'vue'

// 极简共享状态：用例库「载入」时把用例暂存这里，跳到执行页后回填
export const store = reactive({
  pendingCase: null,
})

// 后端地址：按访问主机名自适配（本机=localhost，局域网=对方IP）
export const API = `http://${window.location.hostname}:5001`

export const statusLabels = { running: '执行中', completed: '已完成', failed: '失败' }

export function statusTagType(s) {
  if (s === 'running') return 'warning'
  if (s === 'completed') return 'success'
  if (s === 'failed') return 'danger'
  return 'info'
}
