import paho.mqtt.client as mqtt
import logging
import time

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MQTT_Client")

def on_connect(client, userdata, flags, rc):
    logger.info(f"连接成功，返回码: {rc}")
    # 订阅所有主题
    client.subscribe("#")

def on_message(client, userdata, msg):
    logger.info(f"收到消息 - 主题: {msg.topic}, 消息: {msg.payload.decode()}")

def main():
    # 创建MQTT客户端
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    # 连接到本地MQTT代理
    client.connect("localhost", 1883, 60)
    
    # 启动循环
    client.loop_forever()

if __name__ == "__main__":
    logger.info("启动MQTT客户端...")
    main() 