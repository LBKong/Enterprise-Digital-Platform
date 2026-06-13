from opcua import Client, ua
import time
import datetime

def main():
    # 连接到OPC UA服务器
    client = Client("opc.tcp://plc-simulator:4840")  # 使用容器名称
    try:
        # 连接服务器
        client.connect()
        print("已成功连接到PLC模拟器")

        # 获取Objects节点
        objects = client.get_objects_node()
        
        # 获取PLC节点
        plc = objects.get_child(["2:Simulated_PLC"])
        
        # 获取所有变量节点
        temperature = plc.get_child(["2:Temperature"])
        pressure = plc.get_child(["2:Pressure"])
        running = plc.get_child(["2:Running"])
        speed = plc.get_child(["2:Speed"])
        
        # 写入新值
        print("\n正在写入新值...")
        
        # 设置温度为30度
        temperature.set_value(30.0)
        print("已将温度设置为30.0°C")
        
        # 设置压力为2.5
        pressure.set_value(2.5)
        print("已将压力设置为2.5 bar")
        
        # 切换运行状态
        current_state = running.get_value()
        running.set_value(not current_state)
        print(f"已将运行状态切换为: {'停止' if current_state else '运行'}")
        
        # 设置速度为1500
        speed.set_value(1500)
        print("已将速度设置为1500 RPM")
        
        # 读取并显示新值
        print("\n当前PLC变量值:")
        print(f"温度: {temperature.get_value():.2f}°C")
        print(f"压力: {pressure.get_value():.2f} bar")
        print(f"运行状态: {'运行中' if running.get_value() else '已停止'}")
        print(f"速度: {speed.get_value()} RPM")
            
    finally:
        # 断开连接
        client.disconnect()
        print("\n已断开连接")

if __name__ == "__main__":
    main() 