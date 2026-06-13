<template>
  <div class="devices">
    <!-- 测试按钮 -->
    <el-button type="primary" @click="testButton" style="margin: 20px;">测试按钮</el-button>
    
    <div class="page-header">
      <h2>设备管理</h2>
      <el-button type="primary" @click="showAddDialog" style="margin-left: 20px;">新增设备</el-button>
    </div>
    
    <el-table :data="devices" style="width: 100%">
      <el-table-column prop="id" label="设备ID" width="180"></el-table-column>
      <el-table-column prop="name" label="设备名称" width="180"></el-table-column>
      <el-table-column prop="type" label="设备类型"></el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'working' ? 'success' : 'danger'">
            {{ scope.row.status === 'working' ? '工作中' : (scope.row.status === 'offline' ? '离线' : '故障') }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="工作时间">
        <template #default="scope">
          <span :key="currentTimestamp">
            {{ formatWorkingTime(getRealTimeWorkingTime(scope.row)) }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="scope">
          <el-button size="small" @click="handleEdit(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增设备对话框 -->
    <el-dialog
      v-model="addDialogVisible"
      title="新增设备"
      width="500px"
    >
      <el-form :model="newDevice" :rules="rules" ref="deviceForm" label-width="100px">
        <el-form-item label="设备ID" prop="id">
          <el-input v-model="newDevice.id" placeholder="请输入设备ID"></el-input>
        </el-form-item>
        <el-form-item label="设备名称" prop="name">
          <el-input v-model="newDevice.name" placeholder="请输入设备名称"></el-input>
        </el-form-item>
        <el-form-item label="设备类型" prop="type">
          <el-select v-model="newDevice.type" placeholder="请选择设备类型">
            <el-option label="PLC - 可编程逻辑控制器" value="PLC"></el-option>
            <el-option label="Robotino - 移动机器人" value="Robotino"></el-option>
            <el-option label="CL1 - 堆叠料仓" value="CL1"></el-option>
            <el-option label="CL2 - 堆叠料仓" value="CL2"></el-option>
            <el-option label="BQ1 - 孔检测站" value="BQ1"></el-option>
            <el-option label="WR1 - 分流站" value="WR1"></el-option>
            <el-option label="GL1 - 翻转站" value="GL1"></el-option>
            <el-option label="GL2 - 翻转站" value="GL2"></el-option>
            <el-option label="TM1 - 打孔站" value="TM1"></el-option>
            <el-option label="TM2 - 打孔站" value="TM2"></el-option>
            <el-option label="BG2 - 模拟量测量站" value="BG2"></el-option>
            <el-option label="HL1 - 推出/卸载站" value="HL1"></el-option>
            <el-option label="HL2 - 放入/上料站" value="HL2"></el-option>
            <el-option label="TQ1 - 压装站" value="TQ1"></el-option>
            <el-option label="TQ2 - 压装站" value="TQ2"></el-option>
            <el-option label="CL3 - 缓存站" value="CL3"></el-option>
            <el-option label="CL4 - 高位立体仓库" value="CL4"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleAddDevice">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 编辑设备对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑设备"
      width="500px"
    >
      <el-form :model="editDevice" :rules="rules" ref="editForm" label-width="100px">
        <el-form-item label="设备ID" prop="id">
          <el-input v-model="editDevice.id" disabled></el-input>
        </el-form-item>
        <el-form-item label="设备名称" prop="name">
          <el-input v-model="editDevice.name" placeholder="请输入设备名称"></el-input>
        </el-form-item>
        <el-form-item label="设备类型" prop="type">
          <el-select v-model="editDevice.type" placeholder="请选择设备类型">
            <el-option label="PLC - 可编程逻辑控制器" value="PLC"></el-option>
            <el-option label="Robotino - 移动机器人" value="Robotino"></el-option>
            <el-option label="CL1 - 堆叠料仓" value="CL1"></el-option>
            <el-option label="CL2 - 堆叠料仓" value="CL2"></el-option>
            <el-option label="BQ1 - 孔检测站" value="BQ1"></el-option>
            <el-option label="WR1 - 分流站" value="WR1"></el-option>
            <el-option label="GL1 - 翻转站" value="GL1"></el-option>
            <el-option label="GL2 - 翻转站" value="GL2"></el-option>
            <el-option label="TM1 - 打孔站" value="TM1"></el-option>
            <el-option label="TM2 - 打孔站" value="TM2"></el-option>
            <el-option label="BG2 - 模拟量测量站" value="BG2"></el-option>
            <el-option label="HL1 - 推出/卸载站" value="HL1"></el-option>
            <el-option label="HL2 - 放入/上料站" value="HL2"></el-option>
            <el-option label="TQ1 - 压装站" value="TQ1"></el-option>
            <el-option label="TQ2 - 压装站" value="TQ2"></el-option>
            <el-option label="CL3 - 缓存站" value="CL3"></el-option>
            <el-option label="CL4 - 高位立体仓库" value="CL4"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="设备状态" prop="status">
          <el-select v-model="editDevice.status" placeholder="请选择设备状态">
            <el-option label="工作中" value="working"></el-option>
            <el-option label="离线" value="offline"></el-option>
            <el-option label="故障" value="error"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleEditSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import api from '../api/config'

export default {
  name: 'Devices',
  data() {
    console.log('Devices组件初始化数据')
    return {
      devices: JSON.parse(localStorage.getItem('devices') || '[]'),
      addDialogVisible: false,
      editDialogVisible: false,
      newDevice: {
        id: '',
        name: '',
        type: '',
        status: 'offline',
        working_time: 0,
        last_status_change: null
      },
      editDevice: {
        id: '',
        name: '',
        type: '',
        status: 'offline',
        working_time: 0,
        last_status_change: null
      },
      rules: {
        id: [
          { required: true, message: '请输入设备ID', trigger: 'blur' },
          { min: 3, max: 20, message: '长度在 3 到 20 个字符', trigger: 'blur' }
        ],
        name: [
          { required: true, message: '请输入设备名称', trigger: 'blur' }
        ],
        type: [
          { required: true, message: '请选择设备类型', trigger: 'change' }
        ]
      },
      updateTimer: null,
      // 记录设备的工作开始时间，从localStorage中获取
      workingStartTimes: JSON.parse(localStorage.getItem('workingStartTimes') || '{}'),
      // 当前时间戳，用于触发视图重新渲染
      currentTimestamp: Date.now()
    }
  },
  created() {
    console.log('Devices组件已创建')
    this.fetchDevices()
    
    // 初始化或恢复工作开始时间
    this.initializeWorkingTimes()
    
    // 启动定时更新
    this.startAutoUpdate()
  },
  beforeDestroy() {
    // 组件销毁前清除定时器
    if (this.updateTimer) {
      clearInterval(this.updateTimer)
    }
  },
  methods: {
    // 初始化或恢复工作开始时间
    initializeWorkingTimes() {
      console.log('初始化工作时间', this.workingStartTimes)
      
      // 检查每个设备
      this.devices.forEach(device => {
        // 如果设备处于工作状态
        if (device.status === 'working') {
          // 如果没有保存的开始时间，则设置当前时间
          if (!this.workingStartTimes[device.id]) {
            this.workingStartTimes[device.id] = new Date().getTime()
          }
        } else {
          // 如果设备不在工作状态，确保没有开始时间
          if (this.workingStartTimes[device.id]) {
            delete this.workingStartTimes[device.id]
          }
        }
      })
      
      // 保存回localStorage
      this.saveWorkingStartTimes()
      console.log('初始化后的工作时间', this.workingStartTimes)
    },
    
    // 保存工作开始时间到localStorage
    saveWorkingStartTimes() {
      localStorage.setItem('workingStartTimes', JSON.stringify(this.workingStartTimes))
    },
    
    // 获取实时工作时间
    getRealTimeWorkingTime(device) {
      if (!device) return 0
      
      // 如果设备不在工作状态，直接返回记录的工作时间
      if (device.status !== 'working') {
        return device.working_time || 0
      }
      
      // 如果设备正在工作，计算实时工作时间
      const baseTime = device.working_time || 0
      const startTime = this.workingStartTimes[device.id]
      
      if (!startTime) {
        // 如果没有记录开始时间，从现在开始记录
        this.workingStartTimes[device.id] = new Date().getTime()
        this.saveWorkingStartTimes() // 保存到localStorage
        return baseTime
      }
      
      // 计算当前工作时间（基础时间 + 实时已工作的时间）
      const currentTime = new Date().getTime()
      const elapsedSeconds = Math.floor((currentTime - startTime) / 1000)
      
      return baseTime + elapsedSeconds
    },
    formatWorkingTime(seconds) {
      if (!seconds && seconds !== 0) return '0小时0分钟0秒'
      seconds = Math.floor(seconds) // 确保是整数
      const hours = Math.floor(seconds / 3600)
      const minutes = Math.floor((seconds % 3600) / 60)
      const remainingSeconds = seconds % 60
      return `${hours}小时${minutes}分钟${remainingSeconds}秒`
    },
    startAutoUpdate() {
      // 每秒更新一次时间戳，触发视图更新
      this.updateTimer = setInterval(() => {
        this.currentTimestamp = Date.now()
      }, 1000)
      
      // 每30秒从服务器获取一次设备状态
      setInterval(() => {
        this.updateDeviceStatus()
      }, 30000)
    },
    async updateDeviceStatus() {
      try {
        const response = await api.get('/devices')
        if (response && response.length > 0) {
          // 保存当前时间作为时间点
          const currentTime = new Date().getTime()
          
          // 处理每个设备的状态变更
          response.forEach(newDevice => {
            const oldDevice = this.devices.find(d => d.id === newDevice.id)
            
            // 如果找到了设备且状态变更了
            if (oldDevice && oldDevice.status !== newDevice.status) {
              // 如果从工作状态变为非工作状态
              if (oldDevice.status === 'working') {
                // 计算已工作时间并添加到基础时间
                const workingStart = this.workingStartTimes[oldDevice.id]
                if (workingStart) {
                  const elapsedSeconds = Math.floor((currentTime - workingStart) / 1000)
                  newDevice.working_time = (oldDevice.working_time || 0) + elapsedSeconds
                  delete this.workingStartTimes[oldDevice.id]
                  this.saveWorkingStartTimes() // 保存到localStorage
                }
              } 
              // 如果从非工作状态变为工作状态
              else if (newDevice.status === 'working') {
                // 记录工作开始时间
                this.workingStartTimes[newDevice.id] = currentTime
                this.saveWorkingStartTimes() // 保存到localStorage
              }
            }
          })
          
          this.devices = response
          localStorage.setItem('devices', JSON.stringify(this.devices))
        }
      } catch (error) {
        console.error('更新设备状态失败:', error)
      }
    },
    testButton() {
      console.log('测试按钮被点击')
      this.$message.success('测试按钮点击成功')
      console.log('当前工作时间记录:', this.workingStartTimes)
      console.log('当前时间戳:', this.currentTimestamp)
    },
    async fetchDevices() {
      try {
        console.log('开始获取设备列表...')
        
        try {
          // 尝试从API获取
          const response = await api.get('/devices')
          console.log('API请求成功:', response)
          // 只有在API返回数据时才更新本地数据
          if (response && response.length > 0) {
            // 保存工作时间记录，以防被覆盖
            const savedStartTimes = { ...this.workingStartTimes }
            
            this.devices = response
            localStorage.setItem('devices', JSON.stringify(this.devices))
            
            // 恢复已有的工作开始时间，并只为新的工作状态设备设置时间
            response.forEach(device => {
              if (device.status === 'working') {
                // 如果之前没有记录此设备的工作开始时间，现在设置
                if (!savedStartTimes[device.id]) {
                  savedStartTimes[device.id] = new Date().getTime()
                }
              }
            })
            
            this.workingStartTimes = savedStartTimes
            this.saveWorkingStartTimes()
          }
        } catch (apiError) {
          console.warn('API请求失败，继续使用本地数据:', apiError)
          // API请求失败时，继续使用本地存储的数据
          this.$message.warning('API未连接，使用本地数据')
        }
        
        console.log('当前设备列表:', this.devices)
      } catch (error) {
        console.error('获取设备列表失败:', error)
        this.$message.error('获取设备列表失败：' + (error.response?.data?.detail || error.message))
      }
    },
    showAddDialog() {
      console.log('显示新增设备对话框')
      this.addDialogVisible = true
      this.newDevice = {
        id: '',
        name: '',
        type: '',
        status: 'offline',
        working_time: 0,
        last_status_change: null
      }
    },
    async handleAddDevice() {
      try {
        console.log('开始添加设备:', this.newDevice)
        await this.$refs.deviceForm.validate()
        
        try {
          // 尝试通过API添加设备
          const response = await api.post('/devices/register', this.newDevice)
          console.log('API添加设备成功:', response)
          this.$message.success('设备添加成功')
        } catch (apiError) {
          console.warn('API添加失败，使用本地存储:', apiError.message)
        }
        
        // 在本地设备列表中添加设备
        const device = {
          ...this.newDevice,
          id: this.newDevice.id || `dev-${Date.now()}`,
          status: 'offline',
          working_time: 0,
          last_heartbeat: new Date().toISOString()
        }
        
        // 如果设备状态为工作中，记录开始时间
        if (device.status === 'working') {
          this.workingStartTimes[device.id] = new Date().getTime()
          this.saveWorkingStartTimes()
        }
        
        this.devices.push(device)
        // 更新本地存储
        localStorage.setItem('devices', JSON.stringify(this.devices))
        
        this.addDialogVisible = false
        this.$message.success('设备添加成功')
        console.log('当前设备列表:', this.devices)
      } catch (error) {
        console.error('添加设备失败:', error)
        this.$message.error('设备添加失败：' + (error.response?.data?.detail || error.message))
      }
    },
    handleEdit(row) {
      console.log('编辑设备:', row)
      this.editDevice = { ...row }
      this.editDialogVisible = true
    },
    async handleEditSubmit() {
      try {
        console.log('提交编辑设备:', this.editDevice)
        await this.$refs.editForm.validate()
        
        // 保存当前时间
        const currentTime = new Date().getTime()
        
        // 获取旧设备信息
        const index = this.devices.findIndex(d => d.id === this.editDevice.id)
        if (index !== -1) {
          const oldDevice = this.devices[index]
          
          // 如果状态从工作变为非工作
          if (oldDevice.status === 'working' && this.editDevice.status !== 'working') {
            // 计算已工作时间并添加到基础时间
            const workingStart = this.workingStartTimes[oldDevice.id]
            if (workingStart) {
              const elapsedSeconds = Math.floor((currentTime - workingStart) / 1000)
              this.editDevice.working_time = (oldDevice.working_time || 0) + elapsedSeconds
              delete this.workingStartTimes[oldDevice.id]
              this.saveWorkingStartTimes() // 保存到localStorage
            }
          } 
          // 如果状态从非工作变为工作
          else if (oldDevice.status !== 'working' && this.editDevice.status === 'working') {
            // 记录工作开始时间
            this.workingStartTimes[this.editDevice.id] = currentTime
            this.saveWorkingStartTimes() // 保存到localStorage
          }
        }
        
        try {
          // 尝试通过API更新设备
          const response = await api.put(`/devices/${this.editDevice.id}`, this.editDevice)
          console.log('API更新设备成功:', response)
        } catch (apiError) {
          console.warn('API更新失败，使用本地存储:', apiError.message)
        }
        
        // 在本地设备列表中更新设备
        if (index !== -1) {
          this.devices[index] = { ...this.editDevice }
          // 更新本地存储
          localStorage.setItem('devices', JSON.stringify(this.devices))
        }
        
        this.editDialogVisible = false
        this.$message.success('设备更新成功')
        console.log('当前设备列表:', this.devices)
      } catch (error) {
        console.error('更新设备失败:', error)
        this.$message.error('设备更新失败：' + (error.response?.data?.detail || error.message))
      }
    },
    async handleDelete(row) {
      try {
        console.log('删除设备:', row)
        try {
          // 尝试通过API删除设备
          const response = await api.delete(`/devices/${row.id}`)
          console.log('API删除设备成功:', response)
        } catch (apiError) {
          console.warn('API删除失败，使用本地存储:', apiError.message)
        }
        
        // 从本地设备列表中删除设备
        const index = this.devices.findIndex(d => d.id === row.id)
        if (index !== -1) {
          this.devices.splice(index, 1)
          // 更新本地存储
          localStorage.setItem('devices', JSON.stringify(this.devices))
        }
        
        // 删除开始时间记录
        if (this.workingStartTimes[row.id]) {
          delete this.workingStartTimes[row.id]
          this.saveWorkingStartTimes() // 保存到localStorage
        }
        
        this.$message.success('设备删除成功')
        console.log('当前设备列表:', this.devices)
      } catch (error) {
        console.error('删除设备失败:', error)
        this.$message.error('设备删除失败：' + (error.response?.data?.detail || error.message))
      }
    }
  }
}
</script>

<style scoped>
.devices {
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

.el-table {
  margin-bottom: 20px;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.el-button {
  display: inline-block;
  visibility: visible;
  margin-left: 10px;
}
</style> 