<template>
  <div class="home-container">
    <div class="hero-section">
      <h2>欢迎使用APP UI自动化平台</h2>
      <p>基于Vue框架开发的APP UI自动化测试平台，支持测试案例管理、脚本管理和测试报告管理三大核心模块</p>
      <div class="action-buttons">
        <router-link to="/cases" class="btn btn-primary">进入测试案例管理</router-link>
        <router-link to="/scripts" class="btn btn-secondary">查看脚本管理</router-link>
        <router-link to="/reports" class="btn btn-secondary">查看测试报告</router-link>
      </div>
    </div>
    
    <div class="feature-section">
      <div class="feature-card">
        <h3>测试案例管理</h3>
        <p>创建和管理测试案例，支持富文本编辑测试步骤和预期结果，执行测试并生成脚本</p>
      </div>
      <div class="feature-card">
        <h3>脚本管理</h3>
        <p>管理AI生成的测试脚本，支持脚本与测试案例的双向关联，查看历史脚本</p>
      </div>
      <div class="feature-card">
        <h3>测试报告管理</h3>
        <p>查看测试执行结果，支持按多维度检索和筛选，实现与案例和脚本的关联</p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 0;
}

.hero-section {
  text-align: center;
  padding: 4rem 2rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 3rem;
}

.hero-section h2 {
  font-size: 2.5rem;
  margin-bottom: 1rem;
  color: #333;
}

.hero-section p {
  font-size: 1.25rem;
  margin-bottom: 2rem;
  color: #666;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.action-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
  flex-wrap: wrap;
}

.feature-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
  margin-top: 3rem;
}

.feature-card {
  background-color: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  transition: transform 0.3s, box-shadow 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.feature-card h3 {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #4CAF50;
}

.feature-card p {
  color: #666;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .hero-section {
    padding: 2rem 1rem;
  }
  
  .hero-section h2 {
    font-size: 2rem;
  }
  
  .action-buttons {
    flex-direction: column;
    align-items: center;
  }
  
  .feature-section {
    grid-template-columns: 1fr;
  }
}
</style>