import socket
import threading
import logging
import json
import time

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Message_Broker")

class MessageBroker:
    def __init__(self, host='0.0.0.0', port=1883):
        self.host = host
        self.port = port
        self.clients = {}
        self.topics = {}
        self.message_separator = b'\n'  # 消息分隔符
        
    def handle_client(self, client_socket, address):
        client_id = f"{address[0]}:{address[1]}"
        logger.info(f"新客户端连接: {client_id}")
        self.clients[client_id] = client_socket
        
        buffer = b''
        try:
            while True:
                data = client_socket.recv(1024)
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
                        
                        if topic:
                            logger.info(f"收到消息 - 主题: {topic}, 消息: {payload}")
                            # 存储消息
                            if topic not in self.topics:
                                self.topics[topic] = []
                            self.topics[topic].append(payload)
                            
                            # 转发给其他客户端
                            for cid, sock in self.clients.items():
                                if cid != client_id:
                                    try:
                                        sock.send(message_part + self.message_separator)
                                    except:
                                        logger.error(f"发送消息到客户端 {cid} 失败")
                    except json.JSONDecodeError:
                        logger.error(f"收到无效的JSON数据: {message_part.decode()}")
                    except Exception as e:
                        logger.error(f"处理消息时出错: {e}")
                    
        except Exception as e:
            logger.error(f"处理客户端 {client_id} 时出错: {e}")
        finally:
            if client_id in self.clients:
                del self.clients[client_id]
            client_socket.close()
            logger.info(f"客户端 {client_id} 断开连接")
            
    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind((self.host, self.port))
        server.listen(5)
        logger.info(f"消息代理服务器启动在 {self.host}:{self.port}")
        
        try:
            while True:
                client_socket, address = server.accept()
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.start()
        except KeyboardInterrupt:
            logger.info("正在关闭消息代理服务器...")
            server.close()

if __name__ == "__main__":
    broker = MessageBroker()
    broker.start() 