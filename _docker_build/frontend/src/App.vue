<template>
  <div class="app-container">
    <header class="app-header">
      <h1>贷款AI测试工具</h1>
      <div class="app-subtitle">贷款场景生成 · UI 自动执行 · 客户数据引用 · 可回放报告</div>
      <nav class=app-nav>        <div class=nav-group>          <button class=nav-title>开始测试</button>          <div class=nav-menu>            <router-link to=/app_auto_test>执行测试</router-link>            <router-link to=/app_auto_test/plan>AI生成测试场景</router-link>          </div>        </div>        <div class=nav-group>          <button class=nav-title>用例管理</button>          <div class=nav-menu>            <router-link to=/app_auto_test/library>用例列表</router-link>            <router-link to=/app_auto_test/test-data>客户测试数据</router-link>          </div>        </div>        <div class=nav-group>          <button class=nav-title>测试报告</button>          <div class=nav-menu>            <router-link to=/app_auto_test/history>历史报告</router-link>          </div>        </div>        <div class=nav-group>          <button class=nav-title>系统设置</button>          <div class=nav-menu>            <router-link to=/app_auto_test/config>AI提示词设置</router-link>          </div>        </div>      </nav>
    </header>
    <main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <footer class="app-footer">
      <p>© 2026 贷款AI测试工具</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
  line-height: 1.6;
  color: #333;
  background-color: #f5f5f5;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #0a5bd3 0%, #063e94 100%);
  color: white;
  padding: 1.1rem 2rem 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12);
}

.app-header h1 {
  font-size: 1.7rem;
  margin-bottom: 0.25rem;
  letter-spacing: 0.5px;
}

.app-subtitle {
  font-size: 0.88rem;
  opacity: 0.85;
  margin-bottom: 0.9rem;
}

.app-nav {
  display: flex;
  gap: 0.4rem;
  align-items: flex-end;
}

.nav-group {
  position: relative;
}

.nav-title {
  color: rgba(255, 255, 255, 0.82);
  background: transparent;
  border: 0;
  font-weight: 500;
  font-size: 0.95rem;
  padding: 0.6rem 1.2rem;
  border-radius: 8px 8px 0 0;
  transition: all 0.2s;
  cursor: pointer;
}

.nav-title::after {
  content: '⌄';
  margin-left: 0.35rem;
  font-size: 0.8rem;
}

.nav-group:hover .nav-title {
  color: #fff;
  background-color: rgba(255, 255, 255, 0.12);
}

.nav-menu {
  display: none;
  position: absolute;
  left: 0;
  top: 100%;
  min-width: 180px;
  background: #fff;
  border: 1px solid #dfe7f1;
  border-radius: 0 0 8px 8px;
  box-shadow: 0 12px 28px rgba(15, 36, 64, 0.16);
  overflow: hidden;
  z-index: 20;
}

.nav-group:hover .nav-menu {
  display: block;
}

.app-nav a {
  display: block;
  color: #344054;
  text-decoration: none;
  font-weight: 500;
  font-size: 0.92rem;
  padding: 0.72rem 1rem;
  transition: all 0.2s;
  white-space: nowrap;
}

.app-nav a:hover {
  color: #0a5bd3;
  background-color: #eaf1ff;
}

.app-nav a.router-link-exact-active {
  color: #0a5bd3;
  background-color: #eaf1ff;
  font-weight: 600;
}

.app-main {
  flex: 1;
  padding: 2rem;
}

.app-footer {
  background-color: #333;
  color: white;
  padding: 1rem 2rem;
  text-align: center;
  margin-top: auto;
}

/* 过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 通用样式 */
.container {
  max-width: 1200px;
  margin: 0 auto;
}

.card {
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.btn {
  display: inline-block;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  transition: background-color 0.3s;
}

.btn-primary {
  background-color: #2196F3;
  color: white;
}

.btn-primary:hover {
  background-color: #1976D2;
}

.btn-secondary {
  background-color: #64B5F6;
  color: white;
}

.btn-secondary:hover {
  background-color: #42A5F5;
}

.btn-danger {
  background-color: #f44336;
  color: white;
}

.btn-danger:hover {
  background-color: #da190b;
}

.btn-disabled {
  background-color: #cccccc;
  color: #666666;
  cursor: not-allowed;
}

/* 表单样式 */
.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
}

/* 列表样式 */
.list {
  list-style: none;
}

.list-item {
  padding: 1rem;
  border-bottom: 1px solid #eee;
  transition: background-color 0.3s;
}

.list-item:hover {
  background-color: #f5f5f5;
}

.list-item:last-child {
  border-bottom: none;
}

/* 状态标签 */
.status-tag {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.875rem;
  font-weight: 500;
}

.status-success {
  background-color: #bbdefb;
  color: #1565c0;
}

.status-failed {
  background-color: #f8d7da;
  color: #721c24;
}

.status-pending {
  background-color: #fff3cd;
  color: #856404;
}

/* 加载状态 */
.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 2rem;
}

.loading::after {
  content: '';
  width: 24px;
  height: 24px;
  border: 2px solid #f3f3f3;
  border-top: 2px solid #2196F3;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% {
    transform: rotate(0deg);
  }

  100% {
    transform: rotate(360deg);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-header {
    padding: 1rem;
  }

  .app-header h1 {
    font-size: 1.5rem;
  }

  .app-nav {
    flex-direction: column;
    gap: 0.5rem;
  }

  .app-main {
    padding: 1rem;
  }

  .app-footer {
    padding: 1rem;
  }
}
</style>