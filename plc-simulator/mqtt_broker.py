import paho.mqtt.client as mqtt
import logging
import threading
import time

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MQTT_Broker")

class MQTTBroker:
    def __init__(self):
        self.clients = {}
        self.messages = []
        
    def on_connect(self, client, userdata, flags, rc):
        client_id = client._client_id.decode()
        logger.info(f"客户端 {client_id} 连接成功，返回码: {rc}")
        self.clients[client_id] = client
        
    def on_disconnect(self, client, userdata, rc):
        client_id = client._client_id.decode()
        logger.info(f"客户端 {client_id} 断开连接，返回码: {rc}")
        if client_id in self.clients:
            del self.clients[client_id]
            
    def on_message(self, client, userdata, msg):
        topic = msg.topic
        payload = msg.payload.decode()
        logger.info(f"收到消息 - 主题: {topic}, 消息: {payload}")
        self.messages.append((topic, payload))
        
        # 转发消息给所有订阅了该主题的客户端
        for client_id, client_obj in self.clients.items():
            if client_obj != client:  # 不转发给发送者
                client_obj.publish(topic, payload)
                
    def start(self):
        # 创建MQTT客户端作为代理
        self.broker = mqtt.Client()
        self.broker.on_connect = self.on_connect
        self.broker.on_disconnect = self.on_disconnect
        self.broker.on_message = self.on_message
        
        # 绑定到本地地址
        self.broker.bind("0.0.0.0", 1883)
        
        # 启动代理
        self.broker.loop_start()
        logger.info("MQTT代理服务器已启动")
        
        # 保持主线程运行
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("正在关闭MQTT代理服务器...")
            self.broker.loop_stop()
            self.broker.disconnect()

if __name__ == "__main__":
    logger.info("启动MQTT代理服务器...")
    broker = MQTTBroker()
    broker.start() 