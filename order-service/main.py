from fastapi import FastAPI, HTTPException, Body, Request, Depends
from fastapi.params import Query
from pydantic import BaseModel, validator
from typing import List, Optional
import consul
from datetime import datetime
import pymongo
import os
from kafka import KafkaProducer
import json
from bson.objectid import ObjectId
import time

app = FastAPI(title="订单与生产调度服务")

# 添加订单计数器
order_counter = 0

# 添加根路径路由
@app.get("/api/")
async def root():
    """订单服务根路径"""
    return {
        "service": "Order and Production Scheduling Service",
        "version": "1.0.0",
        "endpoints": {
            "create_order": "/api/orders",
            "get_order": "/api/orders/{order_id}",
            "list_orders": "/api/orders",
            "update_status": "/api/orders/{order_id}/status",
            "update_step": "/api/orders/{order_id}/steps/{step_id}/status",
            "health": "/api/health"
        }
    }

# 连接Consul
def wait_for_consul():
    max_retries = 30
    retry_interval = 1
    for i in range(max_retries):
        try:
            consul_client = consul.Consul(
                host=os.getenv("CONSUL_HOST", "consul"),
                port=int(os.getenv("CONSUL_PORT", 8501))
            )
            consul_client.agent.self()
            print("成功连接到Consul")
            return consul_client
        except Exception as e:
            print(f"等待Consul就绪 ({i+1}/{max_retries}): {e}")
            time.sleep(retry_interval)
    raise Exception("无法连接到Consul")

# 连接MongoDB
def wait_for_mongodb():
    max_retries = 30
    retry_interval = 1
    for i in range(max_retries):
        try:
            mongo_client = pymongo.MongoClient(os.getenv("MONGODB_URI", "mongodb://mongodb:27017"))
            mongo_client.server_info()
            print("成功连接到MongoDB")
            return mongo_client
        except Exception as e:
            print(f"等待MongoDB就绪 ({i+1}/{max_retries}): {e}")
            time.sleep(retry_interval)
    raise Exception("无法连接到MongoDB")

# 连接Kafka
def wait_for_kafka():
    max_retries = 30
    retry_interval = 1
    for i in range(max_retries):
        try:
            kafka_producer = KafkaProducer(
                bootstrap_servers=os.getenv("KAFKA_BROKERS", "kafka:9092").split(","),
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            print("成功连接到Kafka")
            return kafka_producer
        except Exception as e:
            print(f"等待Kafka就绪 ({i+1}/{max_retries}): {e}")
            time.sleep(retry_interval)
    print("警告: 无法连接到Kafka，订单服务将在没有Kafka生产者的情况下继续运行")
    return None

# 等待服务就绪
print("正在等待依赖服务就绪...")
consul_client = None
mongo_client = None
kafka_producer = None
db = None

@app.on_event("startup")
async def startup_event():
    """启动时初始化服务"""
    global consul_client, mongo_client, kafka_producer, db
    try:
        print("订单服务启动中...")
        # 等待依赖服务就绪
        consul_client = wait_for_consul()
        print("Consul连接成功")
        mongo_client = wait_for_mongodb()
        print("MongoDB连接成功")
        
        # 如果Kafka连接失败，继续运行
        try:
            kafka_producer = wait_for_kafka()
            print("Kafka连接成功")
        except Exception as e:
            print(f"警告: 无法连接到Kafka: {e}")
            print("订单服务将在没有Kafka生产者的情况下继续运行")
            kafka_producer = None
        
        db = mongo_client.order_db
        print("MongoDB数据库初始化成功")

        # 注册到Consul
        print("正在注册到Consul...")
        service_id = f"order-service-{os.getenv('HOSTNAME', 'local')}"
        consul_client.agent.service.register(
            name="order-service",
            service_id=service_id,
            address=os.getenv("SERVICE_HOST", "order-service"),
            port=int(os.getenv("SERVICE_PORT", 8002)),
            check={
                "name": "order-service health check",
                "http": f"http://order-service:8002/api/health",
                "interval": "10s",
                "timeout": "5s"
            }
        )
        print(f"订单服务已注册到Consul，服务ID: {service_id}")

        # 检查是否已有数据
        if db.orders.count_documents({}) == 0:
            print("添加模拟订单数据...")
            sample_orders = [
                {
                    "id": "order-001",
                    "product_type": "产品A",
                    "quantity": 100,
                    "status": "in_progress",
                    "created_at": datetime.now(),
                    "updated_at": datetime.now(),
                    "process_steps": [
                        {
                            "step_id": "step-001",
                            "device_id": "device-001",
                            "operation": "加工",
                            "parameters": {"temperature": 180, "duration": 30},
                            "status": "completed"
                        },
                        {
                            "step_id": "step-002",
                            "device_id": "device-002",
                            "operation": "组装",
                            "parameters": {"torque": 50},
                            "status": "pending"
                        }
                    ]
                },
                {
                    "id": "order-002",
                    "product_type": "产品B",
                    "quantity": 50,
                    "status": "pending",
                    "created_at": datetime.now(),
                    "updated_at": datetime.now(),
                    "process_steps": [
                        {
                            "step_id": "step-003",
                            "device_id": "device-003",
                            "operation": "加工",
                            "parameters": {"speed": 1000},
                            "status": "pending"
                        }
                    ]
                }
            ]
            db.orders.insert_many(sample_orders)
            print("模拟订单数据添加完成")
    except Exception as e:
        print(f"启动时出错: {str(e)}")
        raise e

# 工艺流程定义
PROCESS_FLOWS = {
    "产品A": [
        "GM1", "CL1", "BQ1", "WR1", "GL1", "TM1", "BG2", "HL1", "WR1", 
        "HL2", "TQ1", "CL3", "CL4", "GM2"
    ],
    "产品B": [
        "GM1", "CL1", "BQ1", "WR1", "GL2", "TM2", "BG2", "HL1", "WR1", 
        "HL2", "TQ2", "CL3", "CL4", "GM2"
    ],
    "产品A+产品B": [
        "GM1", "CL1", "BQ1", "WR1", 
        # 分流1
        ["GL1", "TM1"], ["GL2", "TM2"],
        # 汇聚1
        "BG2", "HL1", "WR1",
        # 分流2
        ["HL2", "TQ1"], ["HL2", "TQ2"],
        # 汇聚2
        "CL3", "CL4", "GM2"
    ]
}

# 数据模型
class Order(BaseModel):
    id: str
    product_type: str
    quantity: int
    status: str  # pending, processing, completed, cancelled
    created_at: datetime
    updated_at: datetime
    process_steps: List[dict]

    @validator('status')
    def validate_status(cls, v):
        valid_statuses = ['pending', 'processing', 'completed', 'cancelled']
        if v not in valid_statuses:
            raise ValueError(f'状态必须是以下之一: {", ".join(valid_statuses)}')
        return v

    @validator('product_type')
    def validate_product_type(cls, v):
        valid_types = ['产品A', '产品B', '产品A+产品B']
        if v not in valid_types:
            raise ValueError(f'产品类型必须是以下之一: {", ".join(valid_types)}')
        return v

    def generate_process_steps(self):
        """根据产品类型生成工艺流程步骤"""
        steps = []
        flow = PROCESS_FLOWS.get(self.product_type, [])
        step_id = 1

        for device in flow:
            if isinstance(device, list):
                # 处理并行工序
                parallel_steps = []
                for parallel_device in device:
                    parallel_steps.append({
                        "step_id": f"step-{step_id}",
                        "device_id": parallel_device,
                        "operation": "并行加工",
                        "parameters": {},
                        "status": "pending",
                        "is_parallel": True
                    })
                    step_id += 1
                steps.extend(parallel_steps)
            else:
                # 处理普通工序
                steps.append({
                    "step_id": f"step-{step_id}",
                    "device_id": device,
                    "operation": "加工",
                    "parameters": {},
                    "status": "pending",
                    "is_parallel": False
                })
                step_id += 1

        return steps

class ProcessStep(BaseModel):
    step_id: str
    device_id: str
    operation: str
    parameters: dict
    status: str  # pending, in_progress, completed, failed

class StatusUpdate(BaseModel):
    status: str

@app.post("/api/orders")
async def create_order(order: Order):
    """创建新订单"""
    global order_counter
    order_counter += 1
    
    order_dict = order.dict()
    order_dict["id"] = f"订单{order_counter}"
    order_dict["created_at"] = datetime.now()
    order_dict["updated_at"] = datetime.now()
    
    # 生成工艺流程步骤
    order_dict["process_steps"] = order.generate_process_steps()
    
    # 保存到MongoDB
    result = db.orders.insert_one(order_dict)
    
    # 发送到Kafka
    if kafka_producer:
        try:
            kafka_producer.send("new_orders", value=order_dict)
        except Exception as e:
            print(f"发送订单到Kafka失败: {e}")
    
    return {"message": "订单创建成功", "order_id": order_dict["id"]}

@app.get("/api/orders/{order_id}")
async def get_order(order_id: str):
    """获取订单信息"""
    try:
        print(f"正在查询订单ID: {order_id}")
        # 尝试使用id字段查询
        order = db.orders.find_one({"id": order_id}, {"_id": 0})
        if not order:
            # 如果找不到，尝试使用_id字段查询
            try:
                order = db.orders.find_one({"_id": ObjectId(order_id)}, {"_id": 0})
            except:
                pass
        if not order:
            print(f"未找到订单ID: {order_id}")
            raise HTTPException(status_code=404, detail="订单不存在")
        print(f"找到订单: {order}")
        return order
    except Exception as e:
        print(f"获取订单详情时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单详情失败: {str(e)}")

@app.get("/api/orders")
async def list_orders():
    """获取所有订单列表"""
    return list(db.orders.find({}, {"_id": 0}))

@app.put("/api/orders/{order_id}/status")
async def update_order_status(
    order_id: str, 
    status: str = Query(None),  # 从查询参数中获取status
    status_data: dict = Body(None)  # 从请求体中获取status
):
    """更新订单状态"""
    try:
        # 优先从请求体中获取status
        actual_status = None
        if status_data and "status" in status_data:
            actual_status = status_data["status"]
        # 如果请求体中没有，则从查询参数中获取
        elif status:
            actual_status = status
        
        if not actual_status:
            raise HTTPException(status_code=400, detail="缺少status参数")
            
        print(f"更新订单状态: ID={order_id}, 状态={actual_status}")
            
        result = db.orders.update_one(
            {"id": order_id},
            {
                "$set": {
                    "status": actual_status,
                    "updated_at": datetime.now()
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="订单不存在")
            
        return {"message": "订单状态更新成功"}
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        print(f"更新订单状态时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新订单状态失败: {str(e)}")

@app.delete("/api/orders/{order_id}")
async def delete_order(order_id: str):
    """删除订单"""
    try:
        print(f"删除订单: ID={order_id}")
        
        # 从MongoDB中删除订单
        result = db.orders.delete_one({"id": order_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="订单不存在")
            
        # 发送到Kafka
        if kafka_producer:
            try:
                kafka_producer.send("deleted_orders", value={"order_id": order_id})
            except Exception as e:
                print(f"发送删除订单消息到Kafka失败: {e}")
        
        return {"message": "订单删除成功"}
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        print(f"删除订单时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除订单失败: {str(e)}")

@app.post("/api/orders/{order_id}/steps/{step_id}/status")
async def update_step_status(order_id: str, step_id: str, status: str):
    """更新工序状态"""
    result = db.orders.update_one(
        {"id": order_id, "process_steps.step_id": step_id},
        {
            "$set": {
                "process_steps.$.status": status,
                "updated_at": datetime.now()
            }
        }
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="订单或工序不存在")
    return {"message": "工序状态更新成功"}

@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"} 