from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
# import consul  # 暂时注释掉
import json
import os
from datetime import datetime

app = FastAPI(title="设备管理服务")

# 添加根路径路由
@app.get("/")
async def root():
    """设备服务根路径"""
    return {
        "service": "Device Management Service",
        "version": "1.0.0",
        "endpoints": {
            "register": "/devices/register",
            "list": "/devices",
            "get": "/devices/{device_id}",
            "heartbeat": "/devices/{device_id}/heartbeat",
            "remove": "/devices/{device_id}",
            "health": "/health"
        }
    }

# 连接Consul
# consul_client = consul.Consul(
#     host=os.getenv("CONSUL_HOST", "localhost"),
#     port=int(os.getenv("CONSUL_PORT", 8500))
# )

# 数据模型
class Device(BaseModel):
    id: str
    name: str
    type: str  # PLC, Robotino, CL1, CL2: 堆叠料仓; BQ1: 孔检测站; WR1: 分流站; GL1, GL2: 翻转站; TM1, TM2: 打孔站; BG2: 模拟量测量站; HL1: 推出/卸载站; HL2: 放入/上料站; TQ1, TQ2: 压装站; CL3: 缓存站; CL4: 高位立体仓库
    status: str  # working, offline, error
    last_heartbeat: datetime
    working_time: int = 0  # 工作时间（秒）
    last_status_change: datetime = None  # 上次状态改变时间
    metadata: dict

# 设备类型常量
DEVICE_TYPES = {
    "PLC": "可编程逻辑控制器",
    "Robotino": "移动机器人",
    "CL1": "堆叠料仓",
    "CL2": "堆叠料仓",
    "BQ1": "孔检测站",
    "WR1": "分流站",
    "GL1": "翻转站",
    "GL2": "翻转站",
    "TM1": "打孔站",
    "TM2": "打孔站",
    "BG2": "模拟量测量站",
    "HL1": "推出/卸载站",
    "HL2": "放入/上料站",
    "TQ1": "压装站",
    "TQ2": "压装站",
    "CL3": "缓存站",
    "CL4": "高位立体仓库"
}

# 设备状态常量
DEVICE_STATUS = {
    "working": "工作中",
    "offline": "离线",
    "error": "故障"
}

# 内存中的设备列表（实际应用中应该使用数据库）
devices = {}

@app.post("/devices/register")
async def register_device(device: Device):
    """注册新设备"""
    devices[device.id] = device.dict()
    # 注册到Consul
    # consul_client.agent.service.register(
    #     name=f"device-{device.id}",
    #     service_id=device.id,
    #     port=8001,
    #     tags=[device.type]
    # )
    return {"message": "设备注册成功", "device_id": device.id}

@app.get("/devices/{device_id}")
async def get_device(device_id: str):
    """获取设备信息"""
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="设备不存在")
    return devices[device_id]

@app.get("/devices")
async def list_devices():
    """获取所有设备列表"""
    return list(devices.values())

@app.post("/devices/{device_id}/heartbeat")
async def device_heartbeat(device_id: str):
    """设备心跳检测"""
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    current_time = datetime.now()
    device = devices[device_id]
    
    # 如果设备状态发生变化
    if device["status"] != "working":
        device["status"] = "working"
        device["last_status_change"] = current_time
    else:
        # 如果设备处于工作状态，更新工作时间
        if device["last_status_change"]:
            time_diff = (current_time - device["last_status_change"]).total_seconds()
            device["working_time"] += int(time_diff)
            device["last_status_change"] = current_time
    
    device["last_heartbeat"] = current_time
    return {"message": "心跳更新成功", "working_time": device["working_time"]}

@app.get("/devices/{device_id}/working-time")
async def get_device_working_time(device_id: str):
    """获取设备当前工作时间"""
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    device = devices[device_id]
    current_time = datetime.now()
    
    # 如果设备正在工作，计算当前的工作时间
    if device["status"] == "working" and device["last_status_change"]:
        time_diff = (current_time - device["last_status_change"]).total_seconds()
        current_working_time = device["working_time"] + int(time_diff)
    else:
        current_working_time = device["working_time"]
    
    return {"working_time": current_working_time}

@app.post("/devices/{device_id}/status")
async def update_device_status(device_id: str, status: str):
    """更新设备状态"""
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="设备不存在")
    
    if status not in ["working", "offline", "error"]:
        raise HTTPException(status_code=400, detail="无效的状态值")
    
    current_time = datetime.now()
    device = devices[device_id]
    
    # 如果状态发生变化
    if device["status"] != status:
        # 如果之前是工作状态，计算并保存工作时间
        if device["status"] == "working" and device["last_status_change"]:
            time_diff = (current_time - device["last_status_change"]).total_seconds()
            device["working_time"] += int(time_diff)
        
        device["status"] = status
        device["last_status_change"] = current_time
    
    return {"message": "状态更新成功", "working_time": device["working_time"]}

@app.delete("/devices/{device_id}")
async def remove_device(device_id: str):
    """移除设备"""
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="设备不存在")
    del devices[device_id]
    # 从Consul中注销
    # consul_client.agent.service.deregister(device_id)
    return {"message": "设备移除成功"}

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"} 