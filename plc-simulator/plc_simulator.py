import random
import time
import logging
from message_client import MessageClient

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PLC_Simulator")

class PLCSimulator:
    def __init__(self, client_id="plc_simulator"):
        self.client_id = client_id
        self.client = MessageClient()
        self.running = False
        
    def start(self):
        self.client.start()
        self.running = True
        logger.info(f"PLC模拟器 {self.client_id} 已启动")
        
    def stop(self):
        self.running = False
        self.client.stop()
        logger.info(f"PLC模拟器 {self.client_id} 已停止")
        
    def simulate_data(self):
        while self.running:
            try:
                # 模拟温度数据
                temperature = round(random.uniform(20.0, 30.0), 2)
                self.client.send_message("sensors/temperature", {
                    "value": temperature,
                    "unit": "°C",
                    "timestamp": time.time()
                })
                
                # 模拟压力数据
                pressure = round(random.uniform(0.5, 1.5), 2)
                self.client.send_message("sensors/pressure", {
                    "value": pressure,
                    "unit": "bar",
                    "timestamp": time.time()
                })
                
                # 模拟流量数据
                flow = round(random.uniform(100, 500), 2)
                self.client.send_message("sensors/flow", {
                    "value": flow,
                    "unit": "L/min",
                    "timestamp": time.time()
                })
                
                time.sleep(1)  # 每秒发送一次数据
                
            except Exception as e:
                logger.error(f"模拟数据时出错: {e}")
                time.sleep(5)  # 出错后等待5秒再重试

if __name__ == "__main__":
    simulator = PLCSimulator()
    simulator.start()
    
    try:
        simulator.simulate_data()
    except KeyboardInterrupt:
        simulator.stop() 