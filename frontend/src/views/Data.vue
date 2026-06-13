<template>
  <div class="data">
    <!-- 测试按钮 -->
    <el-button type="primary" @click="testButton" style="margin: 20px;">测试按钮</el-button>
    
    <!-- 紧急导航按钮 -->
    <el-button-group style="margin: 0 20px 20px;">
      <el-button type="warning" @click="navigateTo('/')">返回首页</el-button>
      <el-button type="warning" @click="navigateTo('/devices')">设备管理</el-button>
      <el-button type="warning" @click="navigateTo('/orders')">订单管理</el-button>
    </el-button-group>
    
    <div class="page-header">
      <h2>数据分析</h2>
      <div class="header-actions">
        <!-- 删除时间范围选择器和刷新按钮 -->
      </div>
    </div>
    
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.totalDevices }}</div>
          <div class="stat-label">设备总数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.totalOrders }}</div>
          <div class="stat-label">订单总数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.completionRate }}%</div>
          <div class="stat-label">订单完成率</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-value">{{ stats.deviceUptimeRate }}%</div>
          <div class="stat-label">设备在线率</div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表行 1 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>设备状态统计</span>
            </div>
          </template>
          <div ref="deviceStatusChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>生产趋势</span>
              <div class="header-actions">
                <el-button type="primary" size="small" @click="downloadTemplate" style="margin-right: 10px;">
                  下载模板
                </el-button>
                <el-upload
                  class="upload-demo"
                  action="/api/data/upload-excel"
                  :on-success="handleExcelUploadSuccess"
                  :on-error="handleExcelUploadError"
                  :show-file-list="false"
                  accept=".xlsx,.xls"
                >
                  <el-button type="primary" size="small">导入Excel</el-button>
                </el-upload>
              </div>
            </div>
          </template>
          <div ref="productionTrendChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表行 2 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>机器人(GM1)实时数据</span>
            </div>
          </template>
          <div class="robot-data">
            <el-row :gutter="20">
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">速度</div>
                  <div class="data-value">{{ robotData1.speed }} m/s</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">X坐标</div>
                  <div class="data-value">{{ robotData1.position.x }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">Y坐标</div>
                  <div class="data-value">{{ robotData1.position.y }}</div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>机器人(GM2)实时数据</span>
            </div>
          </template>
          <div class="robot-data">
            <el-row :gutter="20">
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">速度</div>
                  <div class="data-value">{{ robotData2.speed }} m/s</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">X坐标</div>
                  <div class="data-value">{{ robotData2.position.x }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="data-item">
                  <div class="data-label">Y坐标</div>
                  <div class="data-value">{{ robotData2.position.y }}</div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表行 3 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>站点实时数据</span>
            </div>
          </template>
          <div class="station-data">
            <el-row :gutter="20">
              <el-col :span="12">
                <div class="data-item">
                  <div class="data-label">打孔站压力</div>
                  <div class="data-value">{{ stationData.pressure }} MPa</div>
                  <div class="data-label">效率</div>
                  <div class="data-value">{{ stationData.efficiency }} 个/分钟</div>
                </div>
              </el-col>
              <el-col :span="12">
                <div class="data-item">
                  <div class="data-label">压装站压力</div>
                  <div class="data-value">{{ pressStationData.pressure }} MPa</div>
                  <div class="data-label">效率</div>
                  <div class="data-value">{{ pressStationData.efficiency }} 个/分钟</div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表行 4：流程模拟 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>订单加工流程模拟</span>
              <el-tooltip content="模拟一个订单从开始到结束的完整加工流程，展示各站点处理时间" placement="top">
                <i class="el-icon-question"></i>
              </el-tooltip>
            </div>
          </template>
          <process-flow-simulation></process-flow-simulation>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import api from '../api/config'
import ProcessFlowSimulation from '../components/ProcessFlowSimulation.vue'

export default {
  name: 'Data',
  components: {
    ProcessFlowSimulation
  },
  data() {
    console.log('Data组件初始化数据')
    return {
      deviceStatusChart: null,
      productionTrendChart: null,
      orderStatusChart: null,
      productTypeChart: null,
      deviceChartType: 'pie',
      trendChartType: 'line',
      stats: {
        totalDevices: 8,
        totalOrders: 15,
        completionRate: 85,
        deviceUptimeRate: 92
      },
      deviceData: [
        { value: 5, name: '在线' },
        { value: 2, name: '离线' },
        { value: 1, name: '故障' }
      ],
      trendData: {
        dates: [],
        receivedOrders: [], // 接收到的订单数量
        completedOrders: [] // 完成的订单数量
      },
      orderStatusData: [
        { value: 40, name: '待处理' },
        { value: 25, name: '处理中' },
        { value: 30, name: '已完成' },
        { value: 5, name: '已取消' }
      ],
      productTypeData: [
        { value: 50, name: '电子产品' },
        { value: 30, name: '机械零件' },
        { value: 20, name: '塑料制品' }
      ],
      robotData1: {
        speed: 0,
        position: {
          x: 0,
          y: 0,
          z: 0
        }
      },
      robotData2: {
        speed: 0,
        position: {
          x: 0,
          y: 0,
          z: 0
        }
      },
      robotData1ErrorShown: false,
      robotData2ErrorShown: false,
      stationData: {
        pressure: 0,
        efficiency: 0
      },
      pressStationData: {
        pressure: 0,
        efficiency: 0
      },
      stationDataErrorShown: false,
      pressStationDataErrorShown: false,
      dataTimer: null,
      dataPollingInterval: null,
      dataErrorShown: false,
      localDevices: [],
      localOrders: []
    }
  },
  created() {
    console.log('Data组件已创建')
    // 从localStorage加载Excel数据
    const savedExcelData = localStorage.getItem('excelData')
    if (savedExcelData) {
      try {
        this.trendData = JSON.parse(savedExcelData)
        console.log('已加载保存的Excel数据:', this.trendData)
      } catch (error) {
        console.error('加载保存的Excel数据失败:', error)
      }
    }
    this.updateLocalData()
    this.startDataPolling()
  },
  mounted() {
    console.log('Data组件已挂载')
    this.initCharts()
    
    // 监听窗口尺寸变化，调整图表大小
    window.addEventListener('resize', this.resizeCharts)
  },
  methods: {
    testButton() {
      console.log('测试按钮被点击')
      this.$message.success('测试按钮点击成功')
    },
    navigateTo(path) {
      console.log('紧急导航到', path)
      this.cleanupResources() // 先清理资源
      this.$router.push(path) // 然后导航
    },
    async fetchData() {
      try {
        console.log('开始获取分析数据...')
        // 尝试从API获取数据
        await this.fetchDeviceStats()
        await this.fetchOrderStats()
        await this.fetchRobotData()
        await this.fetchStationData()
        await this.fetchPressStationData()
      } catch (error) {
        console.error('获取数据失败:', error)
        // 如果API调用失败，使用本地数据
        this.updateLocalData()
      }
    },
    async fetchDeviceStats() {
      try {
        console.log('开始获取设备统计...')
        const response = await api.get('/api/data/devices/status')
        console.log('设备统计API响应:', response)
        
        if (response && response.data) {
          this.stats.totalDevices = response.data.total
          this.deviceData = [
            { value: response.data.online, name: '在线' },
            { value: response.data.offline, name: '离线' },
            { value: response.data.total - response.data.online - response.data.offline, name: '故障' }
          ]
          this.updateDeviceChart()
        }
      } catch (error) {
        console.error('获取设备统计失败:', error)
      }
    },
    async fetchOrderStats() {
      try {
        console.log('开始获取订单统计...')
        const response = await api.get('/api/data/orders/stats')
        console.log('订单统计API响应:', response)
        
        if (response && response.data) {
          this.stats.totalOrders = response.data.total
          this.orderStatusData = [
            { value: response.data.pending || 0, name: '待处理' },
            { value: response.data.processing || 0, name: '处理中' },
            { value: response.data.completed || 0, name: '已完成' },
            { value: response.data.cancelled || 0, name: '已取消' }
          ]
          this.updateOrderChart()
        }
      } catch (error) {
        console.error('获取订单统计失败:', error)
      }
    },
    async fetchRobotData() {
      try {
        console.log('开始获取机器人数据...')
        
        // 获取GM1数据
        try {
          const response1 = await api.get('/api/data/robot/gm1/realtime')
          if (response1 && response1.data) {
            console.log('获取GM1数据成功:', response1.data)
            this.robotData1 = {
              speed: response1.data.speed || 1.5,
              position: response1.data.position || { x: 10, y: 20, z: 0 }
            }
            this.robotData1ErrorShown = false
          }
        } catch (error1) {
          console.error('GM1 API调用出错:', error1)
          if (!this.robotData1ErrorShown) {
            this.$message.error(`获取GM1数据失败，使用模拟数据`)
            this.robotData1ErrorShown = true
          }
          // 使用随机模拟数据而不是固定值
          this.robotData1 = {
            speed: Math.round(Math.random() * 1.5 + 0.5 * 100) / 100, // 0.5-2.0
            position: { 
              x: Math.round(Math.random() * 50 + 10), 
              y: Math.round(Math.random() * 40 + 15), 
              z: Math.round(Math.random() * 10 + 5) 
            }
          }
        }

        // 获取GM2数据
        try {
          const response2 = await api.get('/api/data/robot/gm2/realtime')
          if (response2 && response2.data) {
            console.log('获取GM2数据成功:', response2.data)
            this.robotData2 = {
              speed: response2.data.speed || 1.8,
              position: response2.data.position || { x: 15, y: 25, z: 0 }
            }
            this.robotData2ErrorShown = false
          }
        } catch (error2) {
          console.error('GM2 API调用出错:', error2)
          if (!this.robotData2ErrorShown) {
            this.$message.error(`获取GM2数据失败，使用模拟数据`)
            this.robotData2ErrorShown = true
          }
          // 使用随机模拟数据而不是固定值
          this.robotData2 = {
            speed: Math.round(Math.random() * 1.5 + 0.8 * 100) / 100, // 0.8-2.3
            position: { 
              x: Math.round(Math.random() * 60 + 30), 
              y: Math.round(Math.random() * 50 + 20), 
              z: Math.round(Math.random() * 15 + 8) 
            }
          }
        }
      } catch (error) {
        console.error('获取机器人数据失败:', error.message)
      }
    },
    async fetchStationData() {
      try {
        console.log('开始获取站点数据...')
        const response = await api.get('/api/data/station/drilling-001/realtime')
          .catch(error => {
            console.error('API调用出错:', error)
            throw error
          })
          
        console.log('站点数据API响应:', response)
        
        if (response && response.data) {
          console.log('获取站点数据成功:', response.data)
          this.stationData = {
            pressure: response.data.pressure || 25.5,
            efficiency: response.data.efficiency || 12
          }
          // 重置错误状态
          this.stationDataErrorShown = false
        } else {
          console.warn('站点数据格式不正确:', response)
          throw new Error('站点数据格式不正确')
        }
      } catch (error) {
        console.error('获取站点数据失败:', error.message)
        // 只在第一次失败时显示错误消息
        if (!this.stationDataErrorShown) {
          this.$message.error(`获取站点数据失败，使用模拟数据`)
          this.stationDataErrorShown = true
        }
        // 使用随机模拟数据
        this.stationData = {
          pressure: Math.round((Math.random() * 15 + 20) * 10) / 10,  // 20-35 MPa
          efficiency: Math.round(Math.random() * 7 + 10)  // 10-17 个/分钟
        }
      }
    },
    async fetchPressStationData() {
      try {
        console.log('开始获取压力站数据...')
        const response = await api.get('/api/data/station/press-001/realtime')
          .catch(error => {
            console.error('API调用出错:', error)
            throw error
          })
          
        console.log('压力站数据API响应:', response)
        
        if (response && response.data) {
          console.log('获取压力站数据成功:', response.data)
          this.pressStationData = {
            pressure: response.data.pressure || 30.5,
            efficiency: response.data.efficiency || 15
          }
          // 重置错误状态
          this.pressStationDataErrorShown = false
        } else {
          console.warn('压力站数据格式不正确:', response)
          throw new Error('压力站数据格式不正确')
        }
      } catch (error) {
        console.error('获取压力站数据失败:', error.message)
        // 只在第一次失败时显示错误消息
        if (!this.pressStationDataErrorShown) {
          this.$message.error(`获取压力站数据失败，使用模拟数据`)
          this.pressStationDataErrorShown = true
        }
        // 使用随机模拟数据
        this.pressStationData = {
          pressure: Math.round((Math.random() * 20 + 25) * 10) / 10,  // 25-45 MPa
          efficiency: Math.round(Math.random() * 10 + 12)  // 12-22 个/分钟
        }
      }
    },
    initCharts() {
      // 初始化设备状态图表
      if (this.$refs.deviceStatusChart) {
        this.deviceStatusChart = echarts.init(this.$refs.deviceStatusChart)
        this.updateDeviceChart()
      }

      // 初始化生产趋势图表
      if (this.$refs.productionTrendChart) {
        this.productionTrendChart = echarts.init(this.$refs.productionTrendChart)
        this.updateTrendChart()
      }
      
      // 移除不存在DOM引用的图表初始化
      // this.orderStatusChart = echarts.init(this.$refs.orderStatusChart)
      // this.productTypeChart = echarts.init(this.$refs.productTypeChart)
    },
    updateDeviceChart() {
      if (!this.deviceStatusChart) return
      
      let option = {
        title: {
          text: '设备状态分布',
          left: 'center',
          top: 10
        },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'horizontal',
          bottom: 10,
          left: 'center',
          data: ['在线', '离线', '故障']
        },
        series: [{
          name: '设备状态',
          type: 'pie',
          radius: '50%',
          center: ['50%', '50%'],
          data: this.deviceData,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
      
      this.deviceStatusChart.setOption(option, true)
    },
    updateTrendChart() {
      if (!this.productionTrendChart) return
      
      try {
        let option = {
          title: {
            text: '生产趋势分析'
          },
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'cross',
              crossStyle: {
                color: '#999'
              }
            }
          },
          legend: {
            data: ['接收订单', '完成订单']
          },
          xAxis: {
            type: 'category',
            data: this.trendData.dates || [],
            axisPointer: {
              type: 'shadow'
            }
          },
          yAxis: [
            {
              type: 'value',
              name: '订单数量',
              min: 0,
              axisLabel: {
                formatter: '{value} 个'
              }
            }
          ],
          series: [
            {
              name: '接收订单',
              type: 'line',
              data: this.trendData.receivedOrders || [],
              smooth: true,
              lineStyle: {
                width: 3
              },
              itemStyle: {
                color: '#409EFF'
              }
            },
            {
              name: '完成订单',
              type: 'bar',
              data: this.trendData.completedOrders || [],
              itemStyle: {
                color: '#67C23A'
              }
            }
          ]
        }
        
        this.productionTrendChart.setOption(option, true)
      } catch (error) {
        console.error('更新趋势图表时出错:', error)
      }
    },
    updateAllCharts() {
      try {
        if (this.deviceStatusChart) {
          this.updateDeviceChart()
        }
        if (this.productionTrendChart) {
          this.updateTrendChart()
        }
        if (this.orderStatusChart) {
          this.orderStatusChart.setOption({
            series: [{
              data: this.orderStatusData
            }]
          })
        }
        if (this.productTypeChart) {
          this.productTypeChart.setOption({
            series: [{
              data: [
                this.productTypeData[0].value,
                this.productTypeData[1].value,
                this.productTypeData[2].value
              ]
            }]
          })
        }
      } catch (error) {
        console.error('更新图表时出错:', error)
      }
    },
    resizeCharts() {
      try {
        if (this.deviceStatusChart) {
          this.deviceStatusChart.resize()
        }
        if (this.productionTrendChart) {
          this.productionTrendChart.resize()
        }
        if (this.orderStatusChart) {
          this.orderStatusChart.resize()
        }
        if (this.productTypeChart) {
          this.productTypeChart.resize()
        }
      } catch (error) {
        console.error('调整图表大小时出错:', error)
      }
    },
    startDataPolling() {
      console.log('启动数据轮询')
      // 每5秒更新一次数据
      this.dataPollingInterval = setInterval(() => {
        this.updateLocalData()
      }, 5000)
    },
    stopDataPolling() {
      console.log('停止数据轮询')
      if (this.dataPollingInterval) {
        clearInterval(this.dataPollingInterval)
        this.dataPollingInterval = null
      }
    },
    cleanupResources() {
      console.log('清理资源')
      // 清理定时器
      if (this.dataTimer) {
        clearTimeout(this.dataTimer)
        this.dataTimer = null
      }
      if (this.dataPollingInterval) {
        clearInterval(this.dataPollingInterval)
        this.dataPollingInterval = null
      }
      
      // 移除事件监听器
      window.removeEventListener('resize', this.resizeCharts)
      
      // 销毁图表实例
      if (this.deviceStatusChart) {
        this.deviceStatusChart.dispose()
        this.deviceStatusChart = null
      }
      if (this.productionTrendChart) {
        this.productionTrendChart.dispose()
        this.productionTrendChart = null
      }
      if (this.orderStatusChart) {
        this.orderStatusChart.dispose()
        this.orderStatusChart = null
      }
      if (this.productTypeChart) {
        this.productTypeChart.dispose()
        this.productTypeChart = null
      }
    },
    updateLocalData() {
      // 从本地存储更新数据
      this.localDevices = JSON.parse(localStorage.getItem('devices') || '[]')
      this.localOrders = JSON.parse(localStorage.getItem('orders') || '[]')
      
      // 更新设备统计
      this.updateDeviceStats()
      
      // 更新订单统计
      this.updateOrderStats()
      
      // 尝试获取实时数据
      this.fetchRobotData()
      this.fetchStationData()
      this.fetchPressStationData()
      
      // 更新图表
      this.updateAllCharts()
    },
    updateDeviceStats() {
      const total = this.localDevices.length
      const online = this.localDevices.filter(d => d.status === 'working').length
      const offline = this.localDevices.filter(d => d.status === 'offline').length
      const error = this.localDevices.filter(d => d.status === 'error').length
      
      this.stats.totalDevices = total
      this.deviceData = [
        { value: online, name: '在线' },
        { value: offline, name: '离线' },
        { value: error, name: '故障' }
      ]
      
      // 计算设备在线率
      this.stats.deviceUptimeRate = total > 0 ? Math.round((online / total) * 100) : 0
    },
    updateOrderStats() {
      const total = this.localOrders.length
      const completed = this.localOrders.filter(o => o.status === 'completed').length
      const inProgress = this.localOrders.filter(o => o.status === 'in_progress').length
      const pending = this.localOrders.filter(o => o.status === 'pending').length
      const cancelled = this.localOrders.filter(o => o.status === 'cancelled').length
      
      this.stats.totalOrders = total
      this.orderStatusData = [
        { value: pending, name: '待处理' },
        { value: inProgress, name: '处理中' },
        { value: completed, name: '已完成' },
        { value: cancelled, name: '已取消' }
      ]
      
      // 计算订单完成率
      this.stats.completionRate = total > 0 ? Math.round((completed / total) * 100) : 0
    },
    handleExcelUploadSuccess(response) {
      if (response.success) {
        this.$message.success('Excel数据导入成功')
        this.trendData = response.data
        // 保存数据到localStorage
        localStorage.setItem('excelData', JSON.stringify(response.data))
        this.updateTrendChart()
      } else {
        this.$message.error(response.message || 'Excel数据导入失败')
      }
    },
    handleExcelUploadError(error) {
      console.error('Excel上传失败:', error)
      this.$message.error('Excel数据导入失败，请检查文件格式')
    },
    async downloadTemplate() {
      try {
        console.log('开始下载模板...')
        // 在下载前暂停图表更新
        this.stopDataPolling()
        
        // 直接使用window.open打开下载链接
        window.open('http://127.0.0.1:5000/api/data/download-template', '_blank')
        this.$message.success('模板下载已开始')
        
        // 下载完成后恢复图表更新
        setTimeout(() => {
          this.startDataPolling()
          this.updateAllCharts()
        }, 1000)
      } catch (error) {
        console.error('下载模板失败:', error)
        this.$message.error('下载模板失败，请稍后重试')
        // 确保恢复图表更新
        this.startDataPolling()
      }
    }
  },
  beforeRouteLeave(to, from, next) {
    console.log('准备离开数据分析页面')
    // 清理所有资源
    this.cleanupResources()
    next()
  },
  beforeDestroy() {
    console.log('Data组件即将销毁')
    this.cleanupResources()
  },
  destroyed() {
    console.log('Data组件已销毁')
    this.cleanupResources()
  },
  beforeUnmount() {
    this.stopDataPolling()
    window.removeEventListener('resize', this.resizeCharts)
  }
}
</script>

<style scoped>
.data {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 10px;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
}

.page-header h2 {
  margin: 0;
  color: #303133;
  font-weight: 500;
}

.stat-cards {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
  padding: 10px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin: 5px 0;
}

.stat-trend {
  font-size: 12px;
}

.stat-trend.up {
  color: #67C23A;
}

.stat-trend.down {
  color: #F56C6C;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-row {
  margin-bottom: 20px;
}

.el-card {
  margin-bottom: 20px;
}

.el-button {
  display: inline-block;
  visibility: visible;
  margin-left: 10px;
}

.data-item {
  text-align: center;
  padding: 10px;
}

.data-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.data-value {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
}

.robot-data, .station-data {
  padding: 20px;
}
</style> 