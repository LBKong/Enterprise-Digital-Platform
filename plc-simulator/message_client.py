import socket
import json
import time
import logging
import threading

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Message_Client")

class MessageClient:
    def __init__(self, host='localhost', port=1883):
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
        self.message_separator = b'\n'
        
    def connect(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.connected = True
            logger.info("已连接到消息代理服务器")
        except Exception as e:
            logger.error(f"连接失败: {e}")
            self.connected = False
            
    def send_message(self, topic, payload):
        if not self.connected:
            logger.error("未连接到服务器")
            return False
            
        try:
            message = {
                'topic': topic,
                'payload': payload
            }
            data = json.dumps(message).encode() + self.message_separator
            self.socket.send(data)
            return True
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False
            
    def receive_messages(self):
        buffer = b''
        while self.connected:
            try:
                data = self.socket.recv(1024)
                if not data:
                    break
                    
                buffer += data
                while self.message_separator in buffer:
                    message_part, buffer = buffer.split(self.message_separator, 1)
                    if not message_part:
                        continue
                        
                    try:
                        message = json.loads(message_part.decode())
                        topic = message.get('topic')
                        payload = message.get('payload')
                        logger.info(f"收到消息 - 主题: {topic}, 消息: {payload}")
                    except json.JSONDecodeError:
                        logger.error(f"收到无效的JSON数据: {message_part.decode()}")
            except Exception as e:
                logger.error(f"接收消息时出错: {e}")
                break
                
    def start(self):
        self.connect()
        if self.connected:
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
    def stop(self):
        self.connected = False
        if self.socket:
            self.socket.close()
            logger.info("已断开连接")

if __name__ == "__main__":
    client = MessageClient()
    client.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        client.stop() 