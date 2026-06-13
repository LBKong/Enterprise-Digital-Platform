from opcua import Server
import random
import time
import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def start_server():
    # 创建服务器实例
    server = Server()

    # 获取端口配置
    port = int(os.getenv("OPCUA_PORT", 4840))
    endpoint = f"opc.tcp://0.0.0.0:{port}"
    server.set_endpoint(endpoint)

    # 设置服务器名称
    server.set_server_name("Digital Platform OPC UA Server")

    # 获取对象节点
    objects = server.get_objects_node()

    # 创建机器人节点
    robotino = objects.add_object(2, "Robotino")
    speed = robotino.add_variable(2, "Speed", 0.0)
    position_x = robotino.add_variable(2, "Position/X", 0.0)
    position_y = robotino.add_variable(2, "Position/Y", 0.0)
    position_z = robotino.add_variable(2, "Position/Z", 0.0)

    # 创建工位节点
    punch_station = objects.add_object(2, "PunchStation")
    punch_pressure = punch_station.add_variable(2, "Pressure", 0.0)
    punch_efficiency = punch_station.add_variable(2, "Efficiency", 0.0)
    punch_status = punch_station.add_variable(2, "Status", "idle")

    press_station = objects.add_object(2, "PressStation")
    press_pressure = press_station.add_variable(2, "Pressure", 0.0)
    press_efficiency = press_station.add_variable(2, "Efficiency", 0.0)
    press_status = press_station.add_variable(2, "Status", "idle")

    # 设置变量为可写
    speed.set_writable()
    position_x.set_writable()
    position_y.set_writable()
    position_z.set_writable()
    punch_pressure.set_writable()
    punch_efficiency.set_writable()
    punch_status.set_writable()
    press_pressure.set_writable()
    press_efficiency.set_writable()
    press_status.set_writable()

    # 启动服务器
    logger.info(f"启动OPC UA服务器: {endpoint}")
    server.start()

    try:
        while True:
            # 更新机器人数据
            speed.set_value(round(random.uniform(0.5, 2.0), 2))
            position_x.set_value(round(random.uniform(0, 100), 2))
            position_y.set_value(round(random.uniform(0, 100), 2))
            position_z.set_value(round(random.uniform(0, 50), 2))

            # 更新打孔站数据
            punch_pressure.set_value(round(random.uniform(5.0, 10.0), 2))
            punch_efficiency.set_value(round(random.uniform(20, 30), 2))
            punch_status.set_value(random.choice(["working", "idle", "error"]))

            # 更新压装站数据
            press_pressure.set_value(round(random.uniform(8.0, 15.0), 2))
            press_efficiency.set_value(round(random.uniform(15, 25), 2))
            press_status.set_value(random.choice(["working", "idle", "error"]))

            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("关闭OPC UA服务器...")
        server.stop()

if __name__ == "__main__":
    start_server() 