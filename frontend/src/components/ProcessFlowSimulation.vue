<template>
  <div class="process-flow-simulation">
    <div class="simulation-header">
      <el-button type="primary" @click="startSimulation" :disabled="isSimulating">
        开始模拟
      </el-button>
      <el-button type="danger" @click="resetSimulation" :disabled="!hasSimulated">
        重置模拟
      </el-button>
      <div class="simulation-stats">
        <div class="stat-item">
          <span class="stat-label">订单ID:</span>
          <span class="stat-value">{{ orderId }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">总耗时:</span>
          <span class="stat-value">{{ formatTime(totalTime) }}</span>
        </div>
        <div class="stat-item">
          <span class="stat-label">当前站点:</span>
          <span class="stat-value">{{ currentStation || '未开始' }}</span>
        </div>
      </div>
    </div>

    <!-- 可视化流程图 -->
    <div class="visual-flow-diagram">
      <div class="flow-branch main-branch">
        <!-- 第一行：机器人和堆叠料仓 -->
        <div class="station-block robot-block" :class="{ 'active': currentStation === 'GM1', 'completed': completedStations.includes('GM1') }">
          <div class="station-label">GM1</div>
          <div class="station-desc">移动机器人</div>
        </div>
        <div class="flow-arrow">→</div>
        <div class="station-block" :class="{ 'active': currentStation === 'CL1', 'completed': completedStations.includes('CL1') }">
          <div class="station-label">CL1</div>
          <div class="station-desc">堆叠料仓</div>
        </div>
        <div class="flow-arrow">↓</div>
        
        <!-- 第二行：孔检测和分流 -->
        <div class="station-block" :class="{ 'active': currentStation === 'BQ1', 'completed': completedStations.includes('BQ1') }">
          <div class="station-label">BQ1</div>
          <div class="station-desc">打孔检测</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="station-block" :class="{ 'active': currentStation === 'WR1', 'completed': completedStations.includes('WR1') }">
          <div class="station-label">WR1</div>
          <div class="station-desc">分流站</div>
        </div>
        
        <!-- 分支图 -->
        <div class="branch-container">
          <!-- 左分支 -->
          <div class="flow-branch left-branch">
            <div class="flow-arrow">↙</div>
            <div class="station-block" :class="{ 'active': currentStation === 'GL1', 'completed': completedStations.includes('GL1') }">
              <div class="station-label">GL1</div>
              <div class="station-desc">翻转站</div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="station-block" :class="{ 'active': currentStation === 'TM1', 'completed': completedStations.includes('TM1') }">
              <div class="station-label">TM1</div>
              <div class="station-desc">打孔站</div>
            </div>
          </div>
          
          <!-- 右分支 -->
          <div class="flow-branch right-branch">
            <div class="flow-arrow">↘</div>
            <div class="station-block" :class="{ 'active': currentStation === 'GL2', 'completed': completedStations.includes('GL2') }">
              <div class="station-label">GL2</div>
              <div class="station-desc">翻转站</div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="station-block" :class="{ 'active': currentStation === 'TM2', 'completed': completedStations.includes('TM2') }">
              <div class="station-label">TM2</div>
              <div class="station-desc">打孔站</div>
            </div>
          </div>
        </div>
        
        <!-- 汇合点 -->
        <div class="merge-point">
          <div class="flow-arrow">↓</div>
        </div>
        
        <!-- 模拟测量和推出 -->
        <div class="station-block" :class="{ 'active': currentStation === 'BG2', 'completed': completedStations.includes('BG2') }">
          <div class="station-label">BG2</div>
          <div class="station-desc">模拟测量站</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="station-block" :class="{ 'active': currentStation === 'HL1', 'completed': completedStations.includes('HL1') }">
          <div class="station-label">HL1</div>
          <div class="station-desc">推出站</div>
        </div>
        <div class="flow-arrow">↓</div>
        
        <!-- 添加第二个分流站 -->
        <div class="station-block" :class="{ 'active': currentStation === 'WR1-2', 'completed': completedStations.includes('WR1-2') }">
          <div class="station-label">WR1</div>
          <div class="station-desc">分流站2</div>
        </div>
        
        <!-- 第二次分流和汇合 -->
        <div class="branch-container">
          <!-- 左分支2 -->
          <div class="flow-branch left-branch">
            <div class="flow-arrow">↙</div>
            <div class="station-block" :class="{ 'active': currentStation === 'HL2-1', 'completed': completedStations.includes('HL2-1') }">
              <div class="station-label">HL2</div>
              <div class="station-desc">上料站</div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="station-block" :class="{ 'active': currentStation === 'TQ1', 'completed': completedStations.includes('TQ1') }">
              <div class="station-label">TQ1</div>
              <div class="station-desc">压装站</div>
            </div>
          </div>
          
          <!-- 右分支2 -->
          <div class="flow-branch right-branch">
            <div class="flow-arrow">↘</div>
            <div class="station-block" :class="{ 'active': currentStation === 'HL2-2', 'completed': completedStations.includes('HL2-2') }">
              <div class="station-label">HL2</div>
              <div class="station-desc">上料站</div>
            </div>
            <div class="flow-arrow">↓</div>
            <div class="station-block" :class="{ 'active': currentStation === 'TQ2', 'completed': completedStations.includes('TQ2') }">
              <div class="station-label">TQ2</div>
              <div class="station-desc">压装站</div>
            </div>
          </div>
        </div>
        
        <!-- 汇合点2 -->
        <div class="merge-point">
          <div class="flow-arrow">↓</div>
        </div>
        
        <!-- 缓冲和仓库 -->
        <div class="station-block" :class="{ 'active': currentStation === 'CL3', 'completed': completedStations.includes('CL3') }">
          <div class="station-label">CL3</div>
          <div class="station-desc">缓冲站</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="station-block" :class="{ 'active': currentStation === 'CL4', 'completed': completedStations.includes('CL4') }">
          <div class="station-label">CL4</div>
          <div class="station-desc">高位立体仓库</div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="station-block robot-block" :class="{ 'active': currentStation === 'GM2', 'completed': completedStations.includes('GM2') }">
          <div class="station-label">GM2</div>
          <div class="station-desc">移动机器人</div>
        </div>
      </div>
    </div>

    <!-- 原有的流程图表示 -->
    <div class="process-flow-diagram">
      <div v-for="(station, index) in stations" :key="station.id" 
           :class="['station-node', { 'active': station.id === currentStation, 'completed': completedStations.includes(station.id) }]">
        <div class="station-icon">
          <i :class="getStationIcon(station.id)"></i>
        </div>
        <div class="station-info">
          <div class="station-name">{{ station.name }}</div>
          <div class="station-time">{{ formatTime(station.processingTime) }}</div>
          <div v-if="completedStations.includes(station.id)" class="station-status">已完成</div>
          <div v-else-if="station.id === currentStation" class="station-status processing">处理中...</div>
        </div>
        <div v-if="index < stations.length - 1" :class="['connector', { 'active-connector': isConnectorActive(station.id) }]">
          <i class="el-icon-arrow-right"></i>
        </div>
      </div>
    </div>

    <div class="process-timeline">
      <div class="timeline-header">
        <span>加工流程时间线</span>
      </div>
      <el-timeline>
        <el-timeline-item
          v-for="station in timelineData"
          :key="station.id"
          :timestamp="station.timestamp"
          :type="getTimelineItemType(station.id)"
          :color="getTimelineItemColor(station.id)">
          {{ station.name }}
          <div class="timeline-detail">
            <span>处理时间: {{ formatTime(station.processingTime) }}</span>
          </div>
        </el-timeline-item>
      </el-timeline>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ProcessFlowSimulation',
  data() {
    return {
      orderId: 'ORDER-' + Math.floor(Math.random() * 10000),
      isSimulating: false,
      hasSimulated: false,
      currentStation: '',
      completedStations: [],
      totalTime: 0,
      timelineData: [],
      // 定义加工站点和每个站点的处理时间（单位：秒）
      stations: [
        { id: 'GM1', name: '移动机器人(GM1)', processingTime: 8 },
        { id: 'CL1', name: '堆叠料仓(CL1)', processingTime: 5 },
        { id: 'BQ1', name: '孔检测站(BQ1)', processingTime: 10 },
        { id: 'WR1', name: '分流站(WR1)', processingTime: 3 },
        { id: 'GL1', name: '翻转站(GL1)', processingTime: 8, branch: 'left' },
        { id: 'GL2', name: '翻转站(GL2)', processingTime: 7, branch: 'right' },
        { id: 'TM1', name: '打孔站(TM1)', processingTime: 15, branch: 'left' },
        { id: 'TM2', name: '打孔站(TM2)', processingTime: 14, branch: 'right' },
        { id: 'BG2', name: '模拟测量站(BG2)', processingTime: 12 },
        { id: 'HL1', name: '推出站(HL1)', processingTime: 5 },
        { id: 'WR1-2', name: '分流站(WR1-2)', processingTime: 3 },
        { id: 'HL2-1', name: '上料站(HL2-1)', processingTime: 7, branch: 'left' },
        { id: 'HL2-2', name: '上料站(HL2-2)', processingTime: 6, branch: 'right' },
        { id: 'TQ1', name: '压装站(TQ1)', processingTime: 18, branch: 'left' },
        { id: 'TQ2', name: '压装站(TQ2)', processingTime: 17, branch: 'right' },
        { id: 'CL3', name: '缓冲站(CL3)', processingTime: 6 },
        { id: 'CL4', name: '高位立体仓库(CL4)', processingTime: 10 },
        { id: 'GM2', name: '移动机器人(GM2)', processingTime: 20 }
      ],
      // 定义生产路径
      processingPath: null,
      // 生产路径选项
      pathOptions: [
        // 1mm孔径路径，使用HL2-1和TQ1
        ['GM1', 'CL1', 'BQ1', 'WR1', 'GL1', 'TM1', 'BG2', 'HL1', 'WR1-2', 'HL2-1', 'TQ1', 'CL3', 'CL4', 'GM2'],
        // 2mm孔径路径，使用HL2-2和TQ2
        ['GM1', 'CL1', 'BQ1', 'WR1', 'GL2', 'TM2', 'BG2', 'HL1', 'WR1-2', 'HL2-2', 'TQ2', 'CL3', 'CL4', 'GM2']
      ]
    }
  },
  methods: {
    startSimulation() {
      this.isSimulating = true
      this.hasSimulated = true
      this.completedStations = []
      this.timelineData = []
      this.totalTime = 0
      
      // 生成新订单ID
      this.orderId = 'ORDER-' + Math.floor(Math.random() * 10000)
      
      // 随机选择一条处理路径
      const pathIndex = Math.floor(Math.random() * this.pathOptions.length)
      this.processingPath = this.pathOptions[pathIndex]
      
      // 开始模拟
      this.simulateStationByPath(0)
    },
    
    simulateStationByPath(pathIndex) {
      if (pathIndex >= this.processingPath.length) {
        // 所有站点处理完成
        this.currentStation = ''
        this.isSimulating = false
        return
      }
      
      const stationId = this.processingPath[pathIndex]
      const station = this.stations.find(s => s.id === stationId)
      
      if (!station) {
        console.error('未找到站点:', stationId)
        this.simulateStationByPath(pathIndex + 1)
        return
      }
      
      this.currentStation = station.id
      
      // 将当前站点信息添加到时间线
      const currentTime = new Date()
      const timelineItem = {
        ...station,
        timestamp: currentTime.toLocaleTimeString()
      }
      this.timelineData.push(timelineItem)
      
      // 模拟站点处理时间
      setTimeout(() => {
        // 站点处理完成
        this.completedStations.push(station.id)
        this.totalTime += station.processingTime
        
        // 处理下一个站点
        this.simulateStationByPath(pathIndex + 1)
      }, station.processingTime * 300) // 使用较短的时间来加速模拟，实际是秒数×300毫秒
    },
    
    resetSimulation() {
      this.isSimulating = false
      this.currentStation = ''
      this.completedStations = []
      this.totalTime = 0
      this.timelineData = []
      this.processingPath = null
    },
    
    formatTime(seconds) {
      if (seconds < 60) {
        return `${seconds}秒`
      } else {
        const minutes = Math.floor(seconds / 60)
        const remainingSeconds = seconds % 60
        return `${minutes}分${remainingSeconds}秒`
      }
    },
    
    getStationIcon(stationId) {
      const iconMap = {
        'CL1': 'el-icon-box',
        'BQ1': 'el-icon-view',
        'WR1': 'el-icon-share',
        'WR1-2': 'el-icon-share',
        'GL1': 'el-icon-refresh',
        'TM1': 'el-icon-scissors',
        'BG2': 'el-icon-search',
        'HL1': 'el-icon-upload',
        'HL2': 'el-icon-download',
        'TQ1': 'el-icon-connection',
        'CL3': 'el-icon-notebook-2',
        'CL4': 'el-icon-house',
        'GM2': 'el-icon-mobile'
      }
      
      return iconMap[stationId] || 'el-icon-setting'
    },
    
    isConnectorActive(stationId) {
      const index = this.stations.findIndex(s => s.id === stationId)
      if (index < 0) return false
      
      const nextStation = this.stations[index + 1]
      if (!nextStation) return false
      
      return this.completedStations.includes(stationId) || 
             this.currentStation === nextStation.id ||
             this.completedStations.includes(nextStation.id)
    },
    
    getTimelineItemType(stationId) {
      if (this.currentStation === stationId) return 'primary'
      if (this.completedStations.includes(stationId)) return 'success'
      return 'info'
    },
    
    getTimelineItemColor(stationId) {
      if (this.currentStation === stationId) return '#409EFF'
      if (this.completedStations.includes(stationId)) return '#67C23A'
      return '#909399'
    }
  }
}
</script>

<style scoped>
.process-flow-simulation {
  padding: 20px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.simulation-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.simulation-stats {
  display: flex;
  margin-left: 20px;
}

.stat-item {
  margin-right: 20px;
}

.stat-label {
  font-weight: bold;
  margin-right: 5px;
}

.stat-value {
  color: #303133;
}

.process-flow-diagram {
  display: flex;
  flex-wrap: wrap;
  margin-bottom: 30px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
  position: relative;
}

.station-node {
  display: flex;
  align-items: center;
  min-width: 200px;
  padding: 10px;
  margin: 5px;
  background: #fff;
  border-radius: 4px;
  border: 1px solid #dcdfe6;
  transition: all 0.3s ease;
}

.station-node.active {
  background: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 0 8px rgba(64, 158, 255, 0.6);
}

.station-node.completed {
  background: #f0f9eb;
  border-color: #67c23a;
}

.station-icon {
  font-size: 24px;
  margin-right: 10px;
  color: #909399;
}

.station-node.active .station-icon {
  color: #409eff;
}

.station-node.completed .station-icon {
  color: #67c23a;
}

.station-info {
  flex: 1;
}

.station-name {
  font-weight: bold;
  margin-bottom: 5px;
}

.station-time {
  color: #909399;
  font-size: 12px;
}

.station-status {
  font-size: 12px;
  color: #67c23a;
  margin-top: 3px;
}

.station-status.processing {
  color: #409eff;
}

.connector {
  display: flex;
  align-items: center;
  margin: 0 10px;
  color: #dcdfe6;
}

.active-connector {
  color: #409eff;
}

.process-timeline {
  margin-top: 20px;
}

.timeline-header {
  font-weight: bold;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.timeline-detail {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

/* 可视化流程图样式 */
.visual-flow-diagram {
  margin: 30px 0;
  padding: 20px;
  background: #f0f2f5;
  border-radius: 8px;
  display: flex;
  justify-content: center;
}

.flow-branch {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.station-block {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: #fff;
  border: 2px solid #dcdfe6;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin: 10px 0;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: relative;
}

.station-block.active {
  background: #ecf5ff;
  border-color: #409eff;
  box-shadow: 0 0 12px rgba(64, 158, 255, 0.8);
  transform: scale(1.05);
  z-index: 10;
}

.station-block.completed {
  background: #f0f9eb;
  border-color: #67c23a;
}

.robot-block {
  background: #f0f0ff;
  border-color: #8e88d3;
}

.station-label {
  font-weight: bold;
  font-size: 16px;
  color: #303133;
}

.station-desc {
  font-size: 12px;
  color: #606266;
  margin-top: 4px;
}

.flow-arrow {
  font-size: 24px;
  color: #909399;
  margin: 5px 0;
  font-weight: bold;
}

.branch-container {
  display: flex;
  justify-content: center;
  width: 100%;
  position: relative;
}

.left-branch {
  margin-right: 40px;
}

.right-branch {
  margin-left: 40px;
}

.merge-point {
  margin: 10px 0;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .station-block {
    width: 80px;
    height: 80px;
  }
  
  .station-label {
    font-size: 14px;
  }
  
  .station-desc {
    font-size: 10px;
  }
}
</style> 