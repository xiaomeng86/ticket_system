#!/usr/bin/env python3
"""测试简化的API路由"""

import sys
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 临时重命名__init__.py来避免导入问题
init_path = project_root / "api" / "v1" / "__init__.py"
init_backup = project_root / "api" / "v1" / "__init__.py.bak"
if init_path.exists():
    os.rename(init_path, init_backup)

from fastapi import FastAPI
from fastapi.testclient import TestClient

# 导入我们创建的简化路由
from api.v1.auth_simple import router as auth_router
from api.v1.ticket_simple import router as ticket_router

# 恢复__init__.py
if init_backup.exists():
    os.rename(init_backup, init_path)

# 创建测试应用
app = FastAPI()
app.include_router(auth_router, prefix="/api/v1")
app.include_router(ticket_router, prefix="/api/v1")

client = TestClient(app)


def test_auth_endpoints():
    print("=== 测试认证接口 ===")
    
    # 测试注册
    print("\n1. 测试注册接口 POST /api/v1/auth/register")
    response = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 测试登录
    print("\n2. 测试登录接口 POST /api/v1/auth/login")
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "password123"
    })
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 测试获取用户信息
    print("\n3. 测试获取用户信息 GET /api/v1/auth/me")
    response = client.get("/api/v1/auth/me")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 测试刷新token
    print("\n4. 测试刷新token POST /api/v1/auth/refresh")
    response = client.post("/api/v1/auth/refresh")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 测试登出
    print("\n5. 测试登出 POST /api/v1/auth/logout")
    response = client.post("/api/v1/auth/logout")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")


def test_ticket_endpoints():
    print("\n\n=== 测试工单接口 ===")
    
    # 获取工单列表
    print("\n1. 获取工单列表 GET /api/v1/tickets")
    response = client.get("/api/v1/tickets")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 创建工单
    print("\n2. 创建工单 POST /api/v1/tickets")
    response = client.post("/api/v1/tickets", json={
        "title": "新测试工单",
        "description": "这是一个测试工单",
        "priority": "high"
    })
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    ticket_id = response.json()["id"]
    
    # 获取单个工单
    print(f"\n3. 获取工单详情 GET /api/v1/tickets/{ticket_id}")
    response = client.get(f"/api/v1/tickets/{ticket_id}")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 更新工单
    print(f"\n4. 更新工单 PUT /api/v1/tickets/{ticket_id}")
    response = client.put(f"/api/v1/tickets/{ticket_id}", json={
        "title": "更新后的工单标题",
        "priority": "medium"
    })
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 更新工单状态
    print(f"\n5. 更新工单状态 PATCH /api/v1/tickets/{ticket_id}/status")
    response = client.patch(f"/api/v1/tickets/{ticket_id}/status", json={
        "status": "resolved"
    })
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")
    
    # 删除工单
    print(f"\n6. 删除工单 DELETE /api/v1/tickets/{ticket_id}")
    response = client.delete(f"/api/v1/tickets/{ticket_id}")
    print(f"   状态码: {response.status_code}")
    print(f"   响应: {response.json()}")


if __name__ == "__main__":
    print("开始测试简化的API路由...\n")
    test_auth_endpoints()
    test_ticket_endpoints()
    print("\n\n所有测试完成！")
