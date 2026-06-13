import asyncio
import random
from datetime import datetime
from typing import Dict, List, Union
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from opcua import ua, Server

app = FastAPI()

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # 允许所有来源
    allow_credentials=True,   # 允许携带凭证
    allow_methods=["*"],      # 允许所有方法 
    allow_headers=["*"],      # 允许所有头部
    expose_headers=["*"]      # 公开所有头部
)

class VariableConfig(BaseModel):
    name: str
    type: str
    initial_value: Union[float, int, bool]

class PLCConfig(BaseModel):
    name: str
    variables: List[VariableConfig]

class PLCSimulator:
    def __init__(self, config: PLCConfig):
        self.config = config
        self.server = Server()
        self.server.set_endpoint("opc.tcp://0.0.0.0:4840")
        self.namespace = self.server.register_namespace("PLC_Simulator")
        self.objects = self.server.get_objects_node()
        self.plc_node = self.objects.add_object(self.namespace, config.name)
        self.variables = {}
        self.variable_types = {}  # 存储变量类型
        
        # 初始化变量
        for var in config.variables:
            var_name = var.name
            var_type = var.type
            initial_value = var.initial_value
            self.variable_types[var_name] = var_type  # 记录变量类型
            
            if var_type == "bool":
                self.variables[var_name] = self.plc_node.add_variable(
                    self.namespace, var_name, initial_value, ua.VariantType.Boolean
                )
            elif var_type == "int":
                self.variables[var_name] = self.plc_node.add_variable(
                    self.namespace, var_name, initial_value, ua.VariantType.Int32
                )
            elif var_type == "float":
                self.variables[var_name] = self.plc_node.add_variable(
                    self.namespace, var_name, initial_value, ua.VariantType.Float
                )
            
            self.variables[var_name].set_writable()

    async def start(self):
        self.server.start()
        print(f"PLC Simulator {self.config.name} started")
        
        while True:
            # 模拟数据变化
            for var_name, var_node in self.variables.items():
                var_type = self.variable_types[var_name]
                current_value = var_node.get_value()
                
                if var_type == "bool":
                    new_value = not current_value
                elif var_type == "int":
                    new_value = int(current_value + random.randint(-1, 1))
                else:  # float
                    new_value = current_value + random.uniform(-1, 1)
                    
                var_node.set_value(new_value)
            
            await asyncio.sleep(1)

    def stop(self):
        self.server.stop()

# 默认配置
default_config = PLCConfig(
    name="Simulated_PLC",
    variables=[
        VariableConfig(name="Temperature", type="float", initial_value=25.0),
        VariableConfig(name="Pressure", type="float", initial_value=1.0),
        VariableConfig(name="Running", type="bool", initial_value=True),
        VariableConfig(name="Speed", type="int", initial_value=1000)
    ]
)

plc_simulator = PLCSimulator(default_config)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(plc_simulator.start())

@app.on_event("shutdown")
async def shutdown_event():
    plc_simulator.stop()

@app.get("/")
async def root():
    return {"message": "PLC Simulator is running"}

@app.get("/variables")
async def get_variables():
    return {
        var_name: var_node.get_value()
        for var_name, var_node in plc_simulator.variables.items()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 