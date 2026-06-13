#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
总线数据转换功能测试脚本
用于模拟发送CAN总线和Profinet总线数据，并测试转换层功能
"""

import requests
import json
import struct
import random
import time
from datetime import datetime

# 测试服务器地址
BASE_URL = "http://localhost:8003"  # 或实际运行data-service的地址

# 设备ID列表
ROBOT_IDS = ["robotino-001", "robotino-002"]
PUNCH_STATION_IDS = ["punch-station-001", "punch-station-002"]
PRESS_STATION_IDS = ["press-station-001", "press-station-002"]

def float_to_bytes(value):
    """将浮点数转换为IEEE 754格式的字节列表"""
    packed = struct.pack('!f', value)
    return [b for b in packed]

def create_can_frame(device_id, frame_type):
    """创建CAN总线数据帧"""
    timestamp = datetime.now().isoformat()
    
    # 根据帧类型创建不同的数据
    if frame_type == "robot_speed":
        # 机器人速度 (0.5-2.0 m/s)
        speed = random.uniform(0.5, 2.0)
        can_id = 0x100  # 机器人速度CAN ID
        data = float_to_bytes(speed)
        dlc = len(data)
        
        print(f"创建机器人速度CAN帧: {device_id}, 速度={speed:.2f} m/s")
        
    elif frame_type == "robot_position_x":
        # 机器人X位置 (0-100)
        pos_x = random.uniform(0, 100)
        can_id = 0x101  # 机器人X位置CAN ID
        data = float_to_bytes(pos_x)
        dlc = len(data)
        
        print(f"创建机器人位置X CAN帧: {device_id}, X={pos_x:.2f}")
        
    elif frame_type == "robot_position_y":
        # 机器人Y位置 (0-100)
        pos_y = random.uniform(0, 100)
        can_id = 0x102  # 机器人Y位置CAN ID
        data = float_to_bytes(pos_y)
        dlc = len(data)
        
        print(f"创建机器人位置Y CAN帧: {device_id}, Y={pos_y:.2f}")
        
    elif frame_type == "robot_position_z":
        # 机器人Z位置 (0-10)
        pos_z = random.uniform(0, 10)
        can_id = 0x103  # 机器人Z位置CAN ID
        data = float_to_bytes(pos_z)
        dlc = len(data)
        
        print(f"创建机器人位置Z CAN帧: {device_id}, Z={pos_z:.2f}")
        
    elif frame_type == "station_pressure":
        # 工位压力 (1-10 MPa)
        pressure = random.uniform(1, 10)
        
        # 根据设备ID选择适当的CAN ID
        if device_id in PUNCH_STATION_IDS:
            can_id = 0x200  # 打孔站压力CAN ID
        else:
            can_id = 0x300  # 压装站压力CAN ID
            
        data = float_to_bytes(pressure)
        dlc = len(data)
        
        print(f"创建工位压力CAN帧: {device_id}, 压力={pressure:.2f} MPa")
        
    elif frame_type == "station_efficiency":
        # 工位效率
        if device_id in PUNCH_STATION_IDS:
            # 打孔站效率 (20-30 个/分钟)
            efficiency = random.uniform(20, 30)
            can_id = 0x201  # 打孔站效率CAN ID
        else:
            # 压装站效率 (15-25 个/分钟)
            efficiency = random.uniform(15, 25)
            can_id = 0x301  # 压装站效率CAN ID
            
        data = float_to_bytes(efficiency)
        dlc = len(data)
        
        print(f"创建工位效率CAN帧: {device_id}, 效率={efficiency:.2f} 个/分钟")
        
    else:
        raise ValueError(f"未知的帧类型: {frame_type}")
    
    # 填充数据至8字节(CAN标准)
    while len(data) < 8:
        data.append(0)
    
    # 创建CAN帧对象
    frame = {
        "timestamp": timestamp,
        "can_id": can_id,
        "dlc": dlc,
        "data": data,
        "device_id": device_id
    }
    
    return frame

def create_profinet_frame(device_id, frame_type):
    """创建Profinet总线数据帧"""
    timestamp = datetime.now().isoformat()
    source_mac = "00:1A:2B:3C:4D:5E"  # 模拟源MAC地址
    destination_mac = "FF:FF:FF:FF:FF:FF"  # 模拟目标MAC地址
    
    # 根据帧类型创建不同的数据
    if frame_type == "robot_data":
        # 机器人综合数据：速度和位置
        speed = random.uniform(0.5, 2.0)
        pos_x = random.uniform(0, 100)
        pos_y = random.uniform(0, 100)
        pos_z = random.uniform(0, 10)
        
        frame_id = 0x8000  # 机器人综合数据Profinet帧ID
        
        # 构建有效载荷：前4字节速度，接下来12字节XYZ位置
        payload = float_to_bytes(speed)
        payload.extend(float_to_bytes(pos_x))
        payload.extend(float_to_bytes(pos_y))
        payload.extend(float_to_bytes(pos_z))
        
        print(f"创建机器人综合Profinet帧: {device_id}, 速度={speed:.2f} m/s, 位置=({pos_x:.2f}, {pos_y:.2f}, {pos_z:.2f})")
        
    elif frame_type == "punch_station_data":
        # 打孔站综合数据：压力和效率
        pressure = random.uniform(1, 10)
        efficiency = random.uniform(20, 30)
        
        frame_id = 0x9000  # 打孔站综合数据Profinet帧ID
        
        # 构建有效载荷：前4字节压力，接下来4字节效率
        payload = float_to_bytes(pressure)
        payload.extend(float_to_bytes(efficiency))
        
        print(f"创建打孔站综合Profinet帧: {device_id}, 压力={pressure:.2f} MPa, 效率={efficiency:.2f} 个/分钟")
        
    elif frame_type == "press_station_data":
        # 压装站综合数据：压力和效率
        pressure = random.uniform(1, 10)
        efficiency = random.uniform(15, 25)
        
        frame_id = 0xA000  # 压装站综合数据Profinet帧ID
        
        # 构建有效载荷：前4字节压力，接下来4字节效率
        payload = float_to_bytes(pressure)
        payload.extend(float_to_bytes(efficiency))
        
        print(f"创建压装站综合Profinet帧: {device_id}, 压力={pressure:.2f} MPa, 效率={efficiency:.2f} 个/分钟")
        
    else:
        raise ValueError(f"未知的帧类型: {frame_type}")
    
    # 创建Profinet帧对象
    frame = {
        "timestamp": timestamp,
        "source_mac": source_mac,
        "destination_mac": destination_mac,
        "frame_id": frame_id,
        "payload": payload,
        "device_id": device_id
    }
    
    return frame

def send_can_frame(frame):
    """发送CAN总线数据帧到转换服务"""
    url = f"{BASE_URL}/api/bus/can"
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=frame, timeout=10)
            if response.status_code == 200:
                print(f"CAN帧发送成功: {response.json()}")
                return True
            else:
                print(f"CAN帧发送失败: HTTP {response.status_code}, {response.text}")
                if attempt < max_retries - 1:
                    print(f"正在重试... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                else:
                    return False
        except requests.exceptions.ConnectionError as e:
            print(f"发送CAN帧时出错 (连接问题): {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
        except Exception as e:
            print(f"发送CAN帧时出错: {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
    
    return False

def send_profinet_frame(frame):
    """发送Profinet总线数据帧到转换服务"""
    url = f"{BASE_URL}/api/bus/profinet"
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=frame, timeout=10)
            if response.status_code == 200:
                print(f"Profinet帧发送成功: {response.json()}")
                return True
            else:
                print(f"Profinet帧发送失败: HTTP {response.status_code}, {response.text}")
                if attempt < max_retries - 1:
                    print(f"正在重试... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                else:
                    return False
        except requests.exceptions.ConnectionError as e:
            print(f"发送Profinet帧时出错 (连接问题): {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
        except Exception as e:
            print(f"发送Profinet帧时出错: {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
    
    return False

def send_batch_data(can_frames, profinet_frames):
    """批量发送总线数据"""
    url = f"{BASE_URL}/api/bus/batch"
    data = {}
    max_retries = 3
    
    if can_frames:
        data["can_frames"] = can_frames
    if profinet_frames:
        data["profinet_frames"] = profinet_frames
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=data, timeout=15)
            if response.status_code == 200:
                print(f"批量数据发送成功: {response.json()}")
                return True
            else:
                print(f"批量数据发送失败: HTTP {response.status_code}, {response.text}")
                if attempt < max_retries - 1:
                    print(f"正在重试... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                else:
                    return False
        except requests.exceptions.ConnectionError as e:
            print(f"批量发送数据时出错 (连接问题): {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
        except Exception as e:
            print(f"批量发送数据时出错: {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return False
    
    return False

def query_latest_data(device_id):
    """查询设备最新数据"""
    url = f"{BASE_URL}/api/devices/{device_id}/latest"
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"设备 {device_id} 最新数据:")
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return data
            else:
                print(f"查询最新数据失败: HTTP {response.status_code}, {response.text}")
                if attempt < max_retries - 1:
                    print(f"正在重试... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                else:
                    return None
        except requests.exceptions.ConnectionError as e:
            print(f"查询最新数据时出错 (连接问题): {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return None
        except Exception as e:
            print(f"查询最新数据时出错: {e}")
            if attempt < max_retries - 1:
                print(f"正在重试... ({attempt + 1}/{max_retries})")
                time.sleep(1)
            else:
                return None
    
    return None

def test_can_conversion():
    """测试CAN总线数据转换"""
    print("\n=== 测试CAN总线数据转换 ===")
    
    # 测试机器人速度CAN帧
    robot_id = random.choice(ROBOT_IDS)
    speed_frame = create_can_frame(robot_id, "robot_speed")
    send_can_frame(speed_frame)
    
    # 测试机器人位置CAN帧
    pos_x_frame = create_can_frame(robot_id, "robot_position_x")
    pos_y_frame = create_can_frame(robot_id, "robot_position_y")
    pos_z_frame = create_can_frame(robot_id, "robot_position_z")
    
    send_can_frame(pos_x_frame)
    send_can_frame(pos_y_frame)
    send_can_frame(pos_z_frame)
    
    # 测试打孔站CAN帧
    punch_id = random.choice(PUNCH_STATION_IDS)
    punch_pressure_frame = create_can_frame(punch_id, "station_pressure")
    punch_efficiency_frame = create_can_frame(punch_id, "station_efficiency")
    
    send_can_frame(punch_pressure_frame)
    send_can_frame(punch_efficiency_frame)
    
    # 测试压装站CAN帧
    press_id = random.choice(PRESS_STATION_IDS)
    press_pressure_frame = create_can_frame(press_id, "station_pressure")
    press_efficiency_frame = create_can_frame(press_id, "station_efficiency")
    
    send_can_frame(press_pressure_frame)
    send_can_frame(press_efficiency_frame)
    
    # 查询最新数据
    time.sleep(1)  # 等待数据处理完成
    query_latest_data(robot_id)
    query_latest_data(punch_id)
    query_latest_data(press_id)

def test_profinet_conversion():
    """测试Profinet总线数据转换"""
    print("\n=== 测试Profinet总线数据转换 ===")
    
    # 测试机器人Profinet帧
    robot_id = random.choice(ROBOT_IDS)
    robot_frame = create_profinet_frame(robot_id, "robot_data")
    send_profinet_frame(robot_frame)
    
    # 测试打孔站Profinet帧
    punch_id = random.choice(PUNCH_STATION_IDS)
    punch_frame = create_profinet_frame(punch_id, "punch_station_data")
    send_profinet_frame(punch_frame)
    
    # 测试压装站Profinet帧
    press_id = random.choice(PRESS_STATION_IDS)
    press_frame = create_profinet_frame(press_id, "press_station_data")
    send_profinet_frame(press_frame)
    
    # 查询最新数据
    time.sleep(1)  # 等待数据处理完成
    query_latest_data(robot_id)
    query_latest_data(punch_id)
    query_latest_data(press_id)

def test_batch_processing():
    """测试批量数据处理"""
    print("\n=== 测试批量数据处理 ===")
    
    can_frames = []
    profinet_frames = []
    
    # 创建多个CAN帧
    robot_id = random.choice(ROBOT_IDS)
    can_frames.append(create_can_frame(robot_id, "robot_speed"))
    can_frames.append(create_can_frame(robot_id, "robot_position_x"))
    can_frames.append(create_can_frame(robot_id, "robot_position_y"))
    can_frames.append(create_can_frame(robot_id, "robot_position_z"))
    
    # 创建多个Profinet帧
    punch_id = random.choice(PUNCH_STATION_IDS)
    press_id = random.choice(PRESS_STATION_IDS)
    profinet_frames.append(create_profinet_frame(robot_id, "robot_data"))
    profinet_frames.append(create_profinet_frame(punch_id, "punch_station_data"))
    profinet_frames.append(create_profinet_frame(press_id, "press_station_data"))
    
    # 批量发送数据
    send_batch_data(can_frames, profinet_frames)
    
    # 查询最新数据
    time.sleep(1)  # 等待数据处理完成
    query_latest_data(robot_id)
    query_latest_data(punch_id)
    query_latest_data(press_id)

def main():
    """主函数"""
    print("===== 总线数据转换测试脚本 =====")
    
    print(f"基础URL: {BASE_URL}")
    print(f"机器人设备ID: {ROBOT_IDS}")
    print(f"打孔站设备ID: {PUNCH_STATION_IDS}")
    print(f"压装站设备ID: {PRESS_STATION_IDS}")
    
    test_can_conversion()
    time.sleep(1)
    
    test_profinet_conversion()
    time.sleep(1)
    
    test_batch_processing()

if __name__ == "__main__":
    main() 