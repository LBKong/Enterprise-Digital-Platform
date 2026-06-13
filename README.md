# 微服务化数字中台

这是一个基于微服务架构的数字中台系统，用于柔性产线的教学与演示。

## 系统架构

系统包含以下核心组件：

1. 微服务
   - 设备管理服务 (Device Management Service)
   - 订单与生产调度服务 (Order & Scheduling Service)
   - 数据采集与存储服务 (Data Ingestion & Storage Service)
     - 新增总线数据转换功能：支持将CAN总线和Profinet总线数据转换为标准JSON格式

2. 基础设施
   - API网关 (API Gateway)
   - 服务注册中心 (Consul)
   - 消息队列 (Kafka)
   - 时序数据库 (InfluxDB)
   - 文档数据库 (MongoDB)
   - 前端应用 (Vue.js)

## 技术栈

- 后端：Python (FastAPI)
- 前端：Vue.js + ECharts
- 消息队列：Kafka
- 服务发现：Consul
- 数据存储：InfluxDB (时序数据) + MongoDB (文档数据)
- 容器化：Docker + Docker Compose

## 项目结构

```
.
├── api-gateway/          # API网关服务
├── device-service/       # 设备管理服务
├── order-service/        # 订单与生产调度服务
├── data-service/        # 数据采集与存储服务 (包含总线数据转换功能)
├── frontend/            # 前端应用
├── docker-compose.yml   # Docker编排配置
└── README.md           # 项目说明文档
```

## 快速开始

1. 确保已安装 Docker 和 Docker Compose

2. 克隆项目并进入项目目录
```bash
git clone [项目地址]
cd [项目目录]
```

3. 启动所有服务
```bash
docker-compose up -d
```

4. 访问服务
- 前端应用：http://localhost:8080
- API网关：http://localhost:8000
- Consul UI：http://localhost:8501
- InfluxDB UI：http://localhost:8087
- 设备服务 (http://localhost:8005/):
  服务名称：Device Management Service
  版本：1.0.0
  可用端点列表（register、list、get等）
- 订单服务 (http://localhost:8002/api/):
  服务名称：Order and Production Scheduling Service
  版本：1.0.0
  可用端点列表（create_order、get_order、list_orders等）
- 数据服务 (http://localhost:8003/health):
  服务名称：Data Collection and Storage Service
  版本：1.0.0
  可用端点列表（store_data、query_data、get_metrics等）
  总线数据转换API：/api/bus/can, /api/bus/profinet, /api/bus/batch

## 开发指南

每个微服务都是独立的Python项目，使用FastAPI框架开发。服务间通过Kafka进行异步通信，通过Consul进行服务发现。

### API文档

启动服务后，可以访问以下地址查看API文档：
- API网关：http://localhost:8004/docs 
- 设备服务：http://localhost:8005/docs  
- 订单服务：http://localhost:8002/docs  
- 数据服务：http://localhost:8003/docs
运行 docker-compose up -d 启动所有服务
访问 http://localhost:8080/devices 查看设备管理页面
当您使用本地开发服务器时（cd frontend
                      npm run serve），请使用 http://localhost:8081/devices 访问页面
                      

### 认证

系统使用JWT进行认证，默认用户：
- 用户名：admin
- 密码：admin123

## 总线数据转换功能

系统新增总线数据转换功能，支持将产线上的CAN总线和Profinet总线实时数据转换为标准JSON格式，包括：

- 机器人的速度和位置信息
- 打孔站的压力和效率数据
- 压装站的压力和效率数据

数据转换层部署在数据服务中，通过RESTful API接口提供服务：

- `/api/bus/can` - 处理CAN总线数据
- `/api/bus/profinet` - 处理Profinet总线数据
- `/api/bus/batch` - 批量处理多种总线数据
- `/api/devices/{device_id}/latest` - 获取设备的最新转换数据

详细文档请参考 `data-service/README.md`。

## 注意事项

1. 首次启动时，需要等待所有服务完全启动
2. 确保所有必要的端口未被占用
3. 生产环境部署时请修改默认密码和配置
4. 建议在生产环境中使用HTTPS
5. 定期备份数据库数据 