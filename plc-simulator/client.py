from opcua import Client
import time
import datetime

def main():
    # 连接到OPC UA服务器
    client = Client("opc.tcp://plc-simulator:4840")  # 使用容器名称
    try:
        # 连接服务器
        client.connect()
        print("已成功连接到PLC模拟器")

        # 获取根节点
        root = client.get_root_node()
        
        # 获取Objects节点
        objects = client.get_objects_node()
        
        # 获取PLC节点
        plc = objects.get_child(["2:Simulated_PLC"])  # 2是命名空间索引
        
        # 获取所有变量节点
        temperature = plc.get_child(["2:Temperature"])
        pressure = plc.get_child(["2:Pressure"])
        running = plc.get_child(["2:Running"])
        speed = plc.get_child(["2:Speed"])
        
        # 循环读取和显示变量值
        print("\n开始监控PLC变量...")
        try:
            while True:
                # 读取所有变量的值
                temp_val = temperature.get_value()
                press_val = pressure.get_value()
                run_val = running.get_value()
                speed_val = speed.get_value()
                
                # 打印当前时间和值
                current_time = datetime.datetime.now().strftime("%H:%M:%S")
                print(f"\n时间: {current_time}")
                print(f"温度: {temp_val:.2f}°C")
                print(f"压力: {press_val:.2f} bar")
                print(f"运行状态: {'运行中' if run_val else '已停止'}")
                print(f"速度: {speed_val} RPM")
                
                # 每2秒更新一次
                time.sleep(2)
                
        except KeyboardInterrupt:
            print("\n停止监控...")
            
    finally:
        # 断开连接
        client.disconnect()
        print("已断开连接")

if __name__ == "__main__":
    main() 