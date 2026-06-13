<template>
  <div class="home">
    <h1 class="welcome-title">欢迎使用智能设备管理平台</h1>
    
    <div class="function-cards">
      <router-link to="/devices" class="function-card">
        <div class="icon-wrapper">
          <i class="fas fa-microchip"></i>
        </div>
        <h2>设备管理</h2>
        <p>查看和管理所有设备，包括设备状态、配置和监控</p>
      </router-link>

      <router-link to="/orders" class="function-card">
        <div class="icon-wrapper">
          <i class="fas fa-shopping-cart"></i>
        </div>
        <h2>订单管理</h2>
        <p>处理设备订单，跟踪订单状态和支付情况</p>
      </router-link>

      <router-link to="/data" class="function-card">
        <div class="icon-wrapper">
          <i class="fas fa-chart-line"></i>
        </div>
        <h2>数据分析</h2>
        <p>查看设备数据统计和分析报告</p>
      </router-link>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home'
}
</script>

<style scoped>
.home {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  text-align: center;
}

.welcome-title {
  font-size: 2rem;
  color: #303133;
  margin-bottom: 3rem;
  font-weight: 500;
}

.function-cards {
  display: flex;
  justify-content: center;
  gap: 2rem;
  flex-wrap: wrap;
}

.function-card {
  flex: 1;
  min-width: 300px;
  max-width: 400px;
  background: #fff;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  text-decoration: none;
  color: inherit;
  transition: all 0.3s ease;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.function-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.icon-wrapper {
  width: 80px;
  height: 80px;
  margin: 0 auto 1.5rem;
  background: #ecf5ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-wrapper i {
  font-size: 2.5rem;
  color: #409EFF;
}

.function-card h2 {
  font-size: 1.5rem;
  color: #303133;
  margin-bottom: 1rem;
  font-weight: 500;
}

.function-card p {
  font-size: 1rem;
  color: #606266;
  line-height: 1.6;
  margin: 0;
}
</style> 