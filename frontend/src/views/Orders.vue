<template>
  <div class="orders">
    <!-- 测试按钮 -->
    <el-button type="primary" @click="testButton" style="margin: 20px;">测试按钮</el-button>
    
    <div class="page-header">
      <h2>订单管理</h2>
      <el-button type="primary" @click="showAddDialog" style="margin-left: 20px;">新增订单</el-button>
    </div>
    
    <el-table :data="orders" style="width: 100%">
      <el-table-column prop="id" label="订单ID" width="180"></el-table-column>
      <el-table-column prop="product_type" label="产品类型" width="180"></el-table-column>
      <el-table-column prop="quantity" label="数量"></el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ getStatusText(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间"></el-table-column>
      <el-table-column label="操作">
        <template #default="scope">
          <el-button size="small" @click="handleView(scope.row)">查看</el-button>
          <el-dropdown @command="(command) => handleStatusChange(scope.row, command)">
            <el-button size="small" type="primary">
              更改状态<el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="pending" :disabled="scope.row.status === 'pending'">待处理</el-dropdown-item>
                <el-dropdown-item command="processing" :disabled="scope.row.status === 'processing'">处理中</el-dropdown-item>
                <el-dropdown-item command="completed" :disabled="scope.row.status === 'completed'">已完成</el-dropdown-item>
                <el-dropdown-item command="cancelled" :disabled="scope.row.status === 'cancelled'">已取消</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 新增订单对话框 -->
    <el-dialog
      v-model="addDialogVisible"
      title="新增订单"
      width="500px"
    >
      <el-form :model="newOrder" :rules="rules" ref="orderForm" label-width="100px">
        <el-form-item label="产品类型" prop="product_type">
          <el-select v-model="newOrder.product_type" placeholder="请选择产品类型">
            <el-option label="产品A" value="产品A"></el-option>
            <el-option label="产品B" value="产品B"></el-option>
            <el-option label="产品A+产品B" value="产品A+产品B"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="数量" prop="quantity">
          <el-input-number v-model="newOrder.quantity" :min="1" :max="100"></el-input-number>
        </el-form-item>
        <el-form-item label="客户信息" prop="customer_info">
          <el-input v-model="newOrder.customer_info" placeholder="请输入客户信息"></el-input>
        </el-form-item>
        <el-form-item label="备注" prop="notes">
          <el-input type="textarea" v-model="newOrder.notes" placeholder="请输入备注信息"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleAddOrder">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 订单详情对话框 -->
    <el-dialog
      v-model="viewDialogVisible"
      title="订单详情"
      width="600px"
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="订单ID">{{ currentOrder.id }}</el-descriptions-item>
        <el-descriptions-item label="产品类型">{{ currentOrder.product_type }}</el-descriptions-item>
        <el-descriptions-item label="数量">{{ currentOrder.quantity }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentOrder.status)">
            {{ currentOrder.status }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(currentOrder.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ formatDate(currentOrder.updated_at) }}</el-descriptions-item>
        <el-descriptions-item label="客户信息" :span="2">{{ currentOrder.customer_info }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentOrder.notes }}</el-descriptions-item>
      </el-descriptions>
      
      <div v-if="currentOrder.process_steps && currentOrder.process_steps.length > 0" style="margin-top: 20px;">
        <h3>生产步骤</h3>
        <el-timeline>
          <template v-for="(step, index) in currentOrder.process_steps" :key="step.step_id">
            <el-timeline-item
              :type="getStepStatusType(step.status)"
              :timestamp="formatDate(step.updated_at)"
              :hollow="step.is_parallel"
            >
              <div class="process-step">
                <h4>{{ step.operation }}</h4>
                <p>设备: {{ step.device_id }}</p>
                <p v-if="step.is_parallel" class="parallel-tag">并行工序</p>
              </div>
            </el-timeline-item>
            <!-- 添加汇聚点标记 -->
            <div v-if="isConvergencePoint(index)" class="convergence-point">
              <el-divider content-position="center">汇聚点</el-divider>
            </div>
          </template>
        </el-timeline>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import api from '../api/config'
import { ArrowDown } from '@element-plus/icons-vue'

export default {
  name: 'Orders',
  components: {
    ArrowDown
  },
  data() {
    console.log('Orders组件初始化数据')
    return {
      orders: JSON.parse(localStorage.getItem('orders') || '[]'),
      addDialogVisible: false,
      editDialogVisible: false,
      viewDialogVisible: false,
      currentOrder: null,
      newOrder: {
        id: '',
        product_type: '',
        quantity: 0,
        status: 'pending',
        customer_info: '',
        notes: '',
        process_steps: []
      },
      rules: {
        product_type: [
          { required: true, message: '请选择产品类型', trigger: 'change' }
        ],
        quantity: [
          { required: true, message: '请输入数量', trigger: 'blur' },
          { type: 'number', min: 1, message: '数量必须大于0', trigger: 'blur' }
        ],
        customer_info: [
          { required: true, message: '请输入客户信息', trigger: 'blur' }
        ]
      }
    }
  },
  created() {
    console.log('Orders组件已创建')
    // 不再自动调用 fetchOrders，而是直接使用本地存储的数据
    console.log('从本地存储加载订单数据:', this.orders)
  },
  mounted() {
    console.log('Orders组件已挂载')
    // 测试Element Plus是否正确加载
    if (this.$el) {
      console.log('Element Plus已加载')
    } else {
      console.error('Element Plus未加载')
    }
  },
  methods: {
    testButton() {
      console.log('测试按钮被点击')
      this.$message.success('测试按钮点击成功')
    },
    async fetchOrders() {
      try {
        console.log('开始获取订单列表...')
        try {
          // 尝试从API获取
          const response = await api.get('/api/orders')
          console.log('API请求成功:', response)
          // 只有在API返回数据时才更新本地数据
          if (response && response.length > 0) {
            this.orders = response
            localStorage.setItem('orders', JSON.stringify(this.orders))
          }
        } catch (apiError) {
          console.warn('API请求失败，继续使用本地数据:', apiError)
          // API请求失败时，继续使用本地存储的数据
          this.$message.warning('API未连接，使用本地数据')
        }
      } catch (error) {
        console.error('获取订单列表失败:', error)
        this.$message.error('获取订单列表失败')
      }
    },
    getStatusType(status) {
      const types = {
        pending: 'warning',
        processing: 'primary',
        completed: 'success',
        cancelled: 'danger'
      }
      return types[status] || 'info'
    },
    getStatusText(status) {
      const texts = {
        pending: '待处理',
        processing: '处理中',
        completed: '已完成',
        cancelled: '已取消'
      }
      return texts[status] || status
    },
    showAddDialog() {
      console.log('显示新增订单对话框')
      // 先关闭其他对话框
      this.viewDialogVisible = false
      this.editDialogVisible = false
      
      // 重置新订单数据
      this.newOrder = {
        id: '',
        product_type: '',
        quantity: 0,
        status: 'pending',
        customer_info: '',
        notes: '',
        process_steps: []
      }
      
      // 显示新增对话框
      this.addDialogVisible = true
    },
    async handleAddOrder() {
      try {
        console.log('开始添加订单:', this.newOrder)
        await this.$refs.orderForm.validate()
        
        // 创建新订单对象
        const order = {
          ...this.newOrder,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          process_steps: [] // 初始化空数组，后端会生成实际的工艺流程
        }
        
        try {
          // 尝试通过API添加订单
          const response = await api.post('/api/orders', order)
          console.log('API添加订单成功:', response)
          // 使用API返回的订单ID
          order.id = response.order_id
          
          // 获取完整的订单信息（包含工艺流程）
          const fullOrder = await api.get(`/api/orders/${order.id}`)
          if (fullOrder) {
            order.process_steps = fullOrder.process_steps
          }
        } catch (apiError) {
          console.warn('API添加失败，使用本地存储:', apiError.message)
          // 如果API调用失败，使用本地计数器生成ID
          const localOrders = JSON.parse(localStorage.getItem('orders') || '[]')
          const orderCount = localOrders.length + 1
          order.id = `订单${orderCount}`
          
          // 模拟工艺流程数据
          order.process_steps = this.generateMockProcessSteps(order.product_type)
        }
        
        // 在本地订单列表中添加订单
        this.orders.push(order)
        // 更新本地存储
        localStorage.setItem('orders', JSON.stringify(this.orders))
        
        this.addDialogVisible = false
        this.$message.success('订单添加成功')
        console.log('当前订单列表:', this.orders)
      } catch (error) {
        console.error('添加订单失败:', error)
        this.$message.error('订单添加失败：' + (error.response?.data?.detail || error.message))
      }
    },
    // 添加模拟工艺流程生成方法
    generateMockProcessSteps(productType) {
      const steps = []
      let stepId = 1
      
      switch (productType) {
        case '产品A':
          ['GM1', 'CL1', 'BQ1', 'WR1', 'GL1', 'TM1', 'BG2', 'HL1', 'WR1', 
           'HL2', 'TQ1', 'CL3', 'CL4', 'GM2'].forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '加工',
              parameters: {},
              status: 'pending',
              is_parallel: false
            })
          })
          break
          
        case '产品B':
          ['GM1', 'CL1', 'BQ1', 'WR1', 'GL2', 'TM2', 'BG2', 'HL1', 'WR1', 
           'HL2', 'TQ2', 'CL3', 'CL4', 'GM2'].forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '加工',
              parameters: {},
              status: 'pending',
              is_parallel: false
            })
          })
          break
          
        case '产品A+产品B':
          // 第一阶段
          const firstStage = ['GM1', 'CL1', 'BQ1', 'WR1']
          firstStage.forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '加工',
              parameters: {},
              status: 'pending',
              is_parallel: false
            })
          })
          
          // 并行工序1
          const parallelStage1 = ['GL1', 'TM1', 'GL2', 'TM2']
          parallelStage1.forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '并行加工',
              parameters: {},
              status: 'pending',
              is_parallel: true
            })
          })
          
          // 第二阶段
          const secondStage = ['BG2', 'HL1', 'WR1']
          secondStage.forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '加工',
              parameters: {},
              status: 'pending',
              is_parallel: false
            })
          })
          
          // 并行工序2
          const parallelStage2 = ['HL2', 'TQ1', 'HL2', 'TQ2']
          parallelStage2.forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '并行加工',
              parameters: {},
              status: 'pending',
              is_parallel: true
            })
          })
          
          // 最后阶段
          const finalStage = ['CL3', 'CL4', 'GM2']
          finalStage.forEach(device => {
            steps.push({
              step_id: `step-${stepId++}`,
              device_id: device,
              operation: '加工',
              parameters: {},
              status: 'pending',
              is_parallel: false
            })
          })
          break
      }
      
      return steps
    },
    async handleView(order) {
      try {
        console.log('查看订单:', order)
        // 设置当前订单数据
        this.currentOrder = { ...order }
        // 显示查看对话框
        this.viewDialogVisible = true
        
        try {
          // 尝试从API获取最新数据
          const response = await api.get(`/api/orders/${order.id}`)
          console.log('获取订单详情成功:', response)
          
          // 如果API调用成功，更新当前订单数据
          if (response) {
            this.currentOrder = {
              id: response.id || order.id,
              product_type: response.product_type || order.product_type,
              quantity: response.quantity || order.quantity,
              status: response.status || order.status,
              created_at: response.created_at || order.created_at,
              updated_at: response.updated_at || order.updated_at,
              customer_info: response.customer_info || order.customer_info || '',
              notes: response.notes || order.notes || '',
              process_steps: response.process_steps || order.process_steps || []
            }
          }
        } catch (error) {
          console.error('API获取订单详情失败:', error)
          this.$message.warning('使用本地数据：API未连接')
        }
      } catch (error) {
        console.error('处理订单详情失败:', error)
        this.$message.error('获取订单详情失败：网络错误')
      }
    },
    async handleStatusChange(order, newStatus) {
      try {
        await this.$confirm(`确认将订单状态更改为"${this.getStatusText(newStatus)}"吗？`, '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        try {
          // 尝试通过API更新状态
          await api.put(`/api/orders/${order.id}/status`, { status: newStatus })
          console.log('API更新状态成功')
        } catch (apiError) {
          console.warn('API更新失败，使用本地存储:', apiError.message)
        }
        
        // 更新本地订单状态
        const updatedOrder = { 
          ...order, 
          status: newStatus, 
          updated_at: new Date().toISOString() 
        }
        
        // 更新当前订单列表
        const index = this.orders.findIndex(o => o.id === order.id)
        if (index !== -1) {
          this.orders.splice(index, 1, updatedOrder)
          // 更新本地存储
          localStorage.setItem('orders', JSON.stringify(this.orders))
        }
        
        this.$message.success('订单状态更新成功')
      } catch (error) {
        if (error === 'cancel') {
          console.log('用户取消操作')
          return
        }
        console.error('更新订单状态失败:', error)
        this.$message.error('更新订单状态失败：' + (error.response?.data?.detail || error.message))
      }
    },
    getStepStatusType(status) {
      switch (status) {
        case 'completed':
          return 'success'
        case 'in_progress':
          return 'primary'
        case 'failed':
          return 'danger'
        default:
          return 'info'
      }
    },
    getStepStatusText(status) {
      const texts = {
        pending: '待处理',
        in_progress: '进行中',
        completed: '已完成',
        failed: '失败'
      }
      return texts[status] || status
    },
    isConvergencePoint(index) {
      if (!this.currentOrder.process_steps) return false
      const currentStep = this.currentOrder.process_steps[index]
      const nextStep = this.currentOrder.process_steps[index + 1]
      
      // 如果当前步骤是并行工序，且下一个步骤不是并行工序，则为汇聚点
      return currentStep.is_parallel && nextStep && !nextStep.is_parallel
    },
    formatDate(date) {
      if (!date) return ''
      return new Date(date).toLocaleString()
    },
    async handleEditSubmit() {
      try {
        console.log('提交编辑订单:', this.currentOrder)
        await this.$refs.editForm.validate()
        
        try {
          // 尝试通过API更新订单
          const response = await api.put(`/api/orders/${this.currentOrder.id}`, this.currentOrder)
          console.log('API更新订单成功:', response)
        } catch (apiError) {
          console.warn('API更新失败，使用本地存储:', apiError.message)
        }
        
        // 在本地订单列表中更新订单
        const index = this.orders.findIndex(o => o.id === this.currentOrder.id)
        if (index !== -1) {
          this.orders[index] = {
            ...this.currentOrder,
            updated_at: new Date().toISOString()
          }
          // 更新本地存储
          localStorage.setItem('orders', JSON.stringify(this.orders))
        }
        
        this.editDialogVisible = false
        this.$message.success('订单更新成功')
        console.log('当前订单列表:', this.orders)
      } catch (error) {
        console.error('更新订单失败:', error)
        this.$message.error('订单更新失败：' + (error.response?.data?.detail || error.message))
      }
    },
    async handleDelete(order) {
      try {
        await this.$confirm('确认删除该订单吗？此操作不可恢复！', '警告', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        try {
          // 尝试通过API删除订单
          await api.delete(`/api/orders/${order.id}`)
          console.log('API删除订单成功')
        } catch (apiError) {
          console.warn('API删除失败，使用本地存储:', apiError.message)
        }
        
        // 从本地订单列表中删除订单
        const index = this.orders.findIndex(o => o.id === order.id)
        if (index !== -1) {
          this.orders.splice(index, 1)
          // 更新本地存储
          localStorage.setItem('orders', JSON.stringify(this.orders))
        }
        
        this.$message.success('订单删除成功')
      } catch (error) {
        if (error === 'cancel') {
          console.log('用户取消删除操作')
          return
        }
        console.error('删除订单失败:', error)
        this.$message.error('删除订单失败：' + (error.response?.data?.detail || error.message))
      }
    }
  }
}
</script>

<style scoped>
.orders {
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

.process-step {
  position: relative;
  padding: 10px;
  background-color: #f8f9fa;
  border-radius: 4px;
}

.parallel-tag {
  position: absolute;
  top: 5px;
  right: 5px;
  font-size: 12px;
  color: #409EFF;
  background-color: #ecf5ff;
  padding: 2px 6px;
  border-radius: 4px;
}

.convergence-point {
  margin: 10px 0;
}

.el-timeline-item.is-hollow {
  background-color: #f0f9eb;
}
</style> 