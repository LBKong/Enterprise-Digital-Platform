from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
import consul
import httpx
import os
import logging
from typing import Optional
from fastapi.responses import JSONResponse

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="API网关",
    description="API Gateway Service",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加根路径路由（放在最前面）
@app.get("/")
async def root(request: Request):
    """API Gateway 根路径"""
    logger.info("="*50)
    logger.info("Root path accessed")
    logger.info(f"Request URL: {request.url}")
    logger.info(f"Request headers: {dict(request.headers)}")
    logger.info(f"Request client: {request.client}")
    logger.info("="*50)
    return {
        "message": "API Gateway is running",
        "status": "healthy",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "services": {
            "data_service": "http://data-service:8003",
            "order_service": "http://order-service:8002",
            "device_service": "http://device-service:8001"
        }
    }

# 连接Consul
consul_client = consul.Consul(
    host=os.getenv("CONSUL_HOST", "localhost"),
    port=int(os.getenv("CONSUL_PORT", 8500))
)

# 安全配置
SECRET_KEY = "your-secret-key"  # 在生产环境中应该使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# 用户模型
class User:
    def __init__(self, username: str):
        self.username = username

# 模拟用户数据库
fake_users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("admin123")
    }
}

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_user(username: str):
    if username in fake_users_db:
        user_dict = fake_users_db[username]
        return User(**user_dict)

def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return User(username=username)
    except JWTError:
        raise credentials_exception

@app.post("/api/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # 在实际应用中，这里应该查询数据库验证用户
    if form_data.username == "admin" and form_data.password == "admin123":
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": form_data.username}, expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(
        status_code=401,
        detail="Incorrect username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )

@app.get("/api/devices")
async def list_devices():
    """获取设备列表"""
    # 从Consul获取设备服务地址
    _, services = consul_client.catalog.service("device-service")
    if not services:
        raise HTTPException(status_code=503, detail="设备服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://{service['ServiceAddress']}:{service['ServicePort']}/devices")
        return response.json()

@app.post("/api/devices/{device_id}/status")
async def update_device_status(device_id: str, status: str):
    """更新设备状态"""
    # 从Consul获取设备服务地址
    _, services = consul_client.catalog.service("device-service")
    if not services:
        raise HTTPException(status_code=503, detail="设备服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"http://{service['ServiceAddress']}:{service['ServicePort']}/devices/{device_id}/status",
            params={"status": status}
        )
        return response.json()

@app.get("/api/orders")
async def list_orders():
    """获取订单列表"""
    # 从Consul获取订单服务地址
    _, services = consul_client.catalog.service("order-service")
    if not services:
        raise HTTPException(status_code=503, detail="订单服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://{service['ServiceAddress']}:{service['ServicePort']}/api/orders")
        return response.json()

@app.post("/api/orders")
async def create_order(order: dict, current_user: User = Depends(get_current_user)):
    """创建新订单"""
    # 从Consul获取订单服务地址
    _, services = consul_client.catalog.service("order-service")
    if not services:
        raise HTTPException(status_code=503, detail="订单服务不可用")
    
    service = services[0]
    service_host = service['ServiceAddress'] if service['ServiceAddress'] != '' else 'order-service'
    async with httpx.AsyncClient() as client:
        try:
            url = f"http://{service_host}:{service['ServicePort']}/api/orders"
            logger.info(f"发送创建订单请求到: {url}, 数据: {order}")
            response = await client.post(url, json=order)
            logger.info(f"订单服务响应: 状态码 {response.status_code}")
            return response.json()
        except Exception as e:
            logger.error(f"创建订单失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"创建订单失败: {str(e)}")

@app.get("/api/orders/{order_id}")
async def get_order(order_id: str, current_user: User = Depends(get_current_user)):
    """获取订单详情"""
    # 从Consul获取订单服务地址
    _, services = consul_client.catalog.service("order-service")
    if not services:
        raise HTTPException(status_code=503, detail="订单服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://{service['ServiceAddress']}:{service['ServicePort']}/api/orders/{order_id}")
        return response.json()

@app.put("/api/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status: dict,
    current_user: User = Depends(get_current_user)
):
    """更新订单状态"""
    # 从Consul获取订单服务地址
    _, services = consul_client.catalog.service("order-service")
    if not services:
        raise HTTPException(status_code=503, detail="订单服务不可用")
    
    service = services[0]
    if "status" not in status:
        raise HTTPException(status_code=400, detail="请求体中缺少status字段")
    
    logger.info(f"更新订单状态: {order_id}, 状态: {status}")
    service_host = service['ServiceAddress'] if service['ServiceAddress'] != '' else 'order-service'
    
    async with httpx.AsyncClient() as client:
        try:
            # 尝试通过请求体发送状态
            url = f"http://{service_host}:{service['ServicePort']}/api/orders/{order_id}/status"
            logger.info(f"发送请求到: {url}, 数据: {status}")
            response = await client.put(url, json=status)
            logger.info(f"订单服务响应: 状态码 {response.status_code}")
            return response.json()
        except Exception as e:
            logger.error(f"更新订单状态失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"更新订单状态失败: {str(e)}")

@app.get("/api/data/query")
async def query_data(
    device_id: str,
    metric: str,
    start_time: datetime,
    end_time: datetime,
    current_user: User = Depends(get_current_user)
):
    """查询数据"""
    # 从Consul获取数据服务地址
    _, services = consul_client.catalog.service("data-service")
    if not services:
        raise HTTPException(status_code=503, detail="数据服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://{service['ServiceAddress']}:{service['ServicePort']}/data/query",
            params={
                "device_id": device_id,
                "metric": metric,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat()
            }
        )
        return response.json()

@app.get("/api/data/robot/{device_id}/realtime")
async def get_robot_realtime_data(
    device_id: str,
    current_user: User = Depends(get_current_user)
):
    """获取机器人实时数据"""
    # 从Consul获取数据服务地址
    _, services = consul_client.catalog.service("data-service")
    if not services:
        raise HTTPException(status_code=503, detail="数据服务不可用")
    
    service = services[0]
    service_host = service['ServiceAddress'] if service['ServiceAddress'] != '' else 'data-service'
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"http://{service_host}:{service['ServicePort']}/api/data/robot/{device_id}/realtime"
            )
            return response.json()
        except Exception as e:
            logger.error(f"获取机器人实时数据失败: {e}")
            raise HTTPException(status_code=500, detail="获取机器人实时数据失败")

@app.get("/api/data/station/{device_id}/realtime")
async def get_station_realtime_data(
    device_id: str,
    current_user: User = Depends(get_current_user)
):
    """获取站点实时数据"""
    # 从Consul获取数据服务地址
    _, services = consul_client.catalog.service("data-service")
    if not services:
        raise HTTPException(status_code=503, detail="数据服务不可用")
    
    service = services[0]
    service_host = service['ServiceAddress'] if service['ServiceAddress'] != '' else 'data-service'
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"http://{service_host}:{service['ServicePort']}/api/data/station/{device_id}/realtime"
            )
            return response.json()
        except Exception as e:
            logger.error(f"获取站点实时数据失败: {e}")
            raise HTTPException(status_code=500, detail="获取站点实时数据失败")

@app.post("/api/orders/{order_id}/steps/{step_id}/status")
async def update_step_status(
    order_id: str,
    step_id: str,
    status: str,
    current_user: User = Depends(get_current_user)
):
    """更新工序状态"""
    # 从Consul获取订单服务地址
    _, services = consul_client.catalog.service("order-service")
    if not services:
        raise HTTPException(status_code=503, detail="订单服务不可用")
    
    service = services[0]
    service_host = service['ServiceAddress'] if service['ServiceAddress'] != '' else 'order-service'
    
    logger.info(f"更新工序状态: 订单ID={order_id}, 步骤ID={step_id}, 状态={status}")
    
    async with httpx.AsyncClient() as client:
        try:
            url = f"http://{service_host}:{service['ServicePort']}/api/orders/{order_id}/steps/{step_id}/status"
            logger.info(f"发送请求到: {url}, 状态: {status}")
            response = await client.post(url, params={"status": status})
            logger.info(f"订单服务响应: 状态码 {response.status_code}")
            return response.json()
        except Exception as e:
            logger.error(f"更新工序状态失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"更新工序状态失败: {str(e)}")

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}

@app.get("/plc/data")
async def get_plc_data():
    """获取PLC实时数据"""
    try:
        async with httpx.AsyncClient() as client:
            # 直接连接到PLC模拟器的variables接口
            response = await client.get("http://plc-simulator:8000/variables")
            if response.status_code == 200:
                return response.json()  # 直接返回PLC变量，不包装在data字段中
            else:
                logger.error(f"PLC模拟器服务返回错误: {response.status_code}")
                raise HTTPException(status_code=503, detail="PLC模拟器服务返回错误")
    except Exception as e:
        logger.error(f"获取PLC数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取PLC数据失败: {str(e)}")

@app.post("/plc/data")
async def update_plc_data(data: dict, current_user: User = Depends(get_current_user)):
    """更新PLC数据（尚未实现）"""
    return {"message": "PLC数据更新功能尚未实现"}

@app.get("/api/devices/{device_id}/working-time")
async def get_device_working_time(device_id: str):
    """获取设备当前工作时间"""
    # 从Consul获取设备服务地址
    _, services = consul_client.catalog.service("device-service")
    if not services:
        raise HTTPException(status_code=503, detail="设备服务不可用")
    
    service = services[0]
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://{service['ServiceAddress']}:{service['ServicePort']}/devices/{device_id}/working-time"
        )
        return response.json()

# 错误处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )

# 日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info("="*50)
    logger.info(f"New Request: {request.method} {request.url}")
    logger.info(f"Headers: {dict(request.headers)}")
    logger.info(f"Query params: {dict(request.query_params)}")
    logger.info(f"Path params: {request.path_params}")
    logger.info(f"Client: {request.client}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    logger.info("="*50)
    return response

# 添加调试中间件
@app.middleware("http")
async def debug_middleware(request: Request, call_next):
    logger.info("="*50)
    logger.info(f"Debug - Path: {request.url.path}")
    logger.info(f"Debug - Method: {request.method}")
    logger.info(f"Debug - Headers: {dict(request.headers)}")
    response = await call_next(request)
    logger.info(f"Debug - Response Status: {response.status_code}")
    logger.info("="*50)
    return response 