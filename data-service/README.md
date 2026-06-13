# 数据服务 (Data Service)

数据服务负责管理数据采集、存储和提供查询接口。该服务集成了总线数据转换功能，支持将产线上的CAN总线和Profinet总线数据转换为JSON格式，以便于数字中台进行处理和分析。

## 功能概述

- 数据采集：从各种数据源（OPC UA、MQTT、总线数据等）采集数据
- 数据存储：将数据存储到时序数据库（InfluxDB）和文档数据库（MongoDB）
- 数据转换：将CAN总线和Profinet总线数据转换为标准JSON格式
- 数据查询：提供RESTful API接口用于查询数据

## 总线数据转换

### 支持的总线类型

- **CAN总线**：支持解析CAN数据帧，提取设备状态信息
- **Profinet总线**：支持解析Profinet数据帧，提取设备状态信息

### 转换的数据类型

- **机器人数据**：
  - 速度（m/s）
  - 位置坐标（X、Y、Z）
  
- **打孔站数据**：
  - 压力（MPa）
  - 效率（个/分钟）
  
- **压装站数据**：
  - 压力（MPa）
  - 效率（个/分钟）

## API接口

### 总线数据处理接口

#### 处理CAN总线数据

```
POST /api/bus/can
```

请求体：
```json
{
  "timestamp": "2023-11-15T14:30:00",
  "can_id": 256,
  "dlc": 4,
  "data": [65, 0, 0, 0, 0, 0, 0, 0],
  "device_id": "robotino-001"
}
```

#### 处理Profinet总线数据

```
POST /api/bus/profinet
```

请求体：
```json
{
  "timestamp": "2023-11-15T14:30:00",
  "source_mac": "00:1A:2B:3C:4D:5E",
  "destination_mac": "FF:FF:FF:FF:FF:FF",
  "frame_id": 32768,
  "payload": [65, 0, 0, 0, 66, 0, 0, 0, 67, 0, 0, 0, 68, 0, 0, 0],
  "device_id": "robotino-001"
}
```

#### 批量处理总线数据

```
POST /api/bus/batch
```

请求体：
```json
{
  "can_frames": [
    {
      "timestamp": "2023-11-15T14:30:00",
      "can_id": 256,
      "dlc": 4,
      "data": [65, 0, 0, 0, 0, 0, 0, 0],
      "device_id": "robotino-001"
    }
  ],
  "profinet_frames": [
    {
      "timestamp": "2023-11-15T14:30:00",
      "source_mac": "00:1A:2B:3C:4D:5E",
      "destination_mac": "FF:FF:FF:FF:FF:FF",
      "frame_id": 32768,
      "payload": [65, 0, 0, 0, 66, 0, 0, 0, 67, 0, 0, 0, 68, 0, 0, 0],
      "device_id": "robotino-001"
    }
  ]
}
```

### 数据查询接口

#### 获取设备最新数据

```
GET /api/devices/{device_id}/latest
```

响应体：
```json
{
  "device_id": "robotino-001",
  "data": {
    "speed": 1.5,
    "speed_timestamp": "2023-11-15T14:30:00",
    "speed_source": "can",
    "position": {
      "x": 50.0,
      "y": 60.0,
      "z": 5.0
    },
    "position_timestamp": "2023-11-15T14:30:00",
    "position_source": "profinet"
  },
  "timestamp": "2023-11-15T14:31:00"
}
```

## 数据映射规范

### CAN总线ID映射

- **0x100-0x1FF**: 机器人数据
  - 0x100: 速度数据
  - 0x101: 位置X数据
  - 0x102: 位置Y数据
  - 0x103: 位置Z数据
- **0x200-0x2FF**: 打孔站数据
  - 0x200: 压力数据
  - 0x201: 效率数据
- **0x300-0x3FF**: 压装站数据
  - 0x300: 压力数据
  - 0x301: 效率数据

### Profinet帧ID映射

- **0x8000-0x8FFF**: 机器人数据
  - 0x8000: 综合数据帧 (包含速度和位置)
- **0x9000-0x9FFF**: 打孔站数据
  - 0x9000: 综合数据帧 (包含压力和效率)
- **0xA000-0xAFFF**: 压装站数据
  - 0xA000: 综合数据帧 (包含压力和效率)

## 测试

项目包含一个测试脚本 `test_bus_converter.py`，用于模拟发送CAN和Profinet总线数据并验证转换功能。

运行测试：

```bash
python test_bus_converter.py
```

## 部署

服务通过Docker部署，使用下列环境变量进行配置：

- `CONSUL_HOST`: Consul服务地址
- `CONSUL_PORT`: Consul端口
- `MONGODB_URI`: MongoDB连接URI
- `INFLUXDB_HOST`: InfluxDB服务地址
- `INFLUXDB_PORT`: InfluxDB端口
- `INFLUXDB_TOKEN`: InfluxDB认证令牌
- `INFLUXDB_ORG`: InfluxDB组织名称
- `INFLUXDB_BUCKET`: InfluxDB存储桶名称
- `KAFKA_BROKERS`: Kafka代理服务器列表 