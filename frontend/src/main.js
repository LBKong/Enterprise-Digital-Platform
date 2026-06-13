import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import store from './store'

// 测试日志
console.log('前端应用启动测试 - ' + new Date().toISOString())
console.log('开始初始化Vue应用...')

const app = createApp(App)

console.log('Vue应用实例已创建')

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(ElementPlus)
console.log('Element Plus已注册')

app.use(router)
console.log('Router已注册')

app.use(store)
console.log('Store已注册')

app.mount('#app')
console.log('Vue应用已挂载到#app') 