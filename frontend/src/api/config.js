import axios from 'axios'

// 主API接口
const api = axios.create({
  baseURL: 'http://127.0.0.1:5000/api',  // 直接使用完整的后端URL
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
})

// PLC模拟器API接口 - 添加直接访问模式
const plcApi = axios.create({
  baseURL: process.env.VUE_APP_PLC_API_URL || 'http://localhost:8006',
  timeout: 5000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    console.log('发送请求:', config.url)
    // 从localStorage获取token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('请求拦截器错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    console.log('收到响应:', response)
    // 如果是登录请求，保存token
    if (response.config.url === '/api/auth/login' && response.data.access_token) {
      localStorage.setItem('token', response.data.access_token)
    }
    // 返回响应数据
    return response.data
  },
  error => {
    console.error('API请求失败:', error)
    if (error.response) {
      console.error('错误响应:', error.response)
    } else if (error.request) {
      console.error('未收到响应:', error.request)
    }
    // 如果请求超时，不阻塞用户操作
    if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
      console.warn('请求超时')
    }
    // 如果服务器无响应，不阻塞用户操作
    if (!error.response) {
      console.warn('服务器无响应')
    }
    if (error.response) {
      // 处理错误响应
      switch (error.response.status) {
        case 401:
          // 未授权，清除token
          localStorage.removeItem('token')
          // 如果不是登录请求，则尝试重新登录
          if (!error.config.url.includes('/api/auth/login')) {
            const formData = new URLSearchParams();
            formData.append('username', 'admin');
            formData.append('password', 'admin123');
            return api.post('/api/auth/login', formData, {
              headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
              }
            }).then(response => {
              // 使用新token重试原请求
              error.config.headers['Authorization'] = `Bearer ${response.access_token}`
              return api.request(error.config)
            })
          }
          break
        case 403:
          // 权限不足
          console.error('权限不足')
          break
        case 500:
          // 服务器错误
          console.error('服务器错误')
          break
        default:
          console.error('请求失败')
      }
    }
    return Promise.reject(error)
  }
)

export default api

// 设备相关接口
function getDevices() {
  return api.get('/devices')
}

function registerDevice(device) {
  return api.post('/devices/register', device)
}

function updateDevice(id, device) {
  return api.put(`/devices/${id}`, device)
}

function deleteDevice(id) {
  return api.delete(`/devices/${id}`)
}

// 订单相关接口
function getOrders() {
  return api.get('/orders')
}

function createOrder(order) {
  return api.post('/orders', order)
}

function updateOrder(id, order) {
  return api.put(`/orders/${id}`, order)
}

function deleteOrder(id) {
  return api.delete(`/orders/${id}`)
}

// 数据相关接口
function getData(timeRange) {
  return api.get('/data', { params: { timeRange } })
}

// PLC数据接口
function getPLCData() {
  // 直接从PLC模拟器获取数据
  return plcApi.get('/variables')
}

function updatePLCData(data) {
  return plcApi.post('/variables', data)
}

// 流程模拟相关接口
function getProcessFlowTemplate() {
  return api.get('/data/process-flow/template')
}

function simulateProcessFlow(orderData) {
  return api.post('/data/process-flow/simulate', orderData)
}

export {
  getDevices,
  registerDevice,
  updateDevice,
  deleteDevice,
  getOrders,
  createOrder,
  updateOrder,
  deleteOrder,
  getData,
  getPLCData,
  updatePLCData,
  getProcessFlowTemplate,
  simulateProcessFlow
} 