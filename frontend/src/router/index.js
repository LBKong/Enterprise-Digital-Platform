import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Devices from '../views/Devices.vue'
import Orders from '../views/Orders.vue'
import Data from '../views/Data.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/devices',
    name: 'Devices',
    component: Devices
  },
  {
    path: '/orders',
    name: 'Orders',
    component: Orders
  },
  {
    path: '/data',
    name: 'Data',
    component: Data
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router 