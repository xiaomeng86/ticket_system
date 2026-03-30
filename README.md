# FastAPI工单系统 (Ticket System MVP)

<p align="center">
  <img src="https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png" alt="FastAPI Logo" width="200">
</p>

<p align="center">
  <strong>企业级工单管理系统</strong> | JWT双Token认证 | RBAC权限控制 | 异步高性能
</p>

<p align="center">
  <a href="#快速启动">快速启动</a> •
  <a href="#技术栈">技术栈</a> •
  <a href="#架构设计">架构设计</a> •
  <a href="#api文档">API文档</a>
</p>

---

## 项目介绍

Ticket System MVP 是一个基于 **FastAPI** 构建的企业级工单管理系统，采用现代化的分层架构设计，提供完整的工单生命周期管理、用户认证授权和权限控制功能。

### 核心特性

| 特性 | 说明 |
|------|------|
| **JWT双Token认证** | Access Token + Refresh Token 机制，安全且支持自动续期 |
| **RBAC权限模型** | 基于角色的访问控制，灵活配置用户权限 |
| **工单全生命周期** | 创建、分配、处理、关闭、重开工单完整流程 |
| **异步高性能** | 基于 Python async/await，支持高并发请求 |
| **分层架构** | API → Service → DAL → Model 清晰分层，易于维护和扩展 |
| **自动API文档** | 内置 Swagger UI 和 ReDoc 文档 |
| **容器化部署** | Docker + Docker Compose 一键启动 |

---

## 技术栈

### 后端框架
- **Python 3.10+** - 现代 Python 版本，支持类型注解和异步特性
- **FastAPI 0.109.0+** - 高性能异步 Web 框架，自动生成 OpenAPI 文档
- **Pydantic 2.5+** - 数据验证和序列化

### 数据层
- **SQLAlchemy 2.0+** - ORM 框架，支持异步操作
- **aiomysql 0.2+** - MySQL 异步驱动
- **Alembic 1.13+** - 数据库迁移工具
- **MySQL 8.0** - 关系型数据库

### 缓存与消息
- **Redis 7.0** - 高性能缓存和会话存储

### 认证与安全
- **python-jose** - JWT Token 生成与验证
- **passlib[bcrypt]** - 密码哈希加密
- **pydantic[email]** - 邮箱验证

### 部署与运维
- **Docker & Docker Compose** - 容器化部署
- **Uvicorn** - ASGI 服务器

---

## 快速启动

### 方式一：Docker 一键启动（推荐）

最简单的启动方式，无需安装 Python 环境。

#### 步骤 1: 克隆项目

```bash
git clone <repository-url>
cd ticket_system_mvp
```

#### 步骤 2: 配置环境变量

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑 .env 文件，配置数据库和 Redis 密码
# 必须修改以下配置项：
# - MYSQL_ROOT_PASSWORD
# - MYSQL_PASSWORD
# - REDIS_PASSWORD
# - JWT_SECRET_KEY（生产环境务必修改）
```

#### 步骤 3: 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f app
```

#### 步骤 4: 执行数据库迁移

```bash
# 进入应用容器
docker-compose exec app bash

# 执行迁移
alembic upgrade head

# 退出容器
exit
```

#### 步骤 5: 访问服务

- **API 文档 (Swagger UI)**: http://localhost:8000/docs
- **API 文档 (ReDoc)**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/health

### 方式二：本地 Python 启动

适合开发和调试环境。

#### 步骤 1: 创建虚拟环境

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

#### 步骤 2: 安装依赖

```bash
pip install -r requirements.txt
```

#### 步骤 3: 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，根据实际情况配置
```

#### 步骤 4: 启动 MySQL 和 Redis

确保本地已安装并启动 MySQL 8.0 和 Redis 7.0，或者使用 Docker 启动：

```bash
# 仅启动数据库服务
docker-compose up -d mysql redis
```

#### 步骤 5: 执行数据库迁移

```bash
alembic upgrade head
```

#### 步骤 6: 启动服务

```bash
# 开发模式（热重载）
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 测试账号

系统预置了测试账号，方便快速体验功能：

| 角色 | 邮箱 | 密码 | 权限说明 |
|------|------|------|----------|
| **管理员** | `admin@test.com` | `123456` | 所有权限，可管理用户和角色 |
| **普通用户** | `user@test.com` | `123456` | 创建工单、查看自己的工单 |

> **注意**: 首次启动后，需要先调用注册接口创建用户，或者通过数据库初始化脚本创建。

---

## 核心接口说明

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/auth/register` | 用户注册 |
| POST | `/api/v1/auth/login` | 用户登录，获取双 Token |
| POST | `/api/v1/auth/refresh` | 刷新 Access Token |
| POST | `/api/v1/auth/logout` | 用户登出 |
| GET | `/api/v1/auth/me` | 获取当前用户信息 |

### 工单接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/v1/tickets` | 获取工单列表 | 登录用户 |
| POST | `/api/v1/tickets` | 创建工单 | 登录用户 |
| GET | `/api/v1/tickets/{id}` | 获取工单详情 | 工单相关人员 |
| PUT | `/api/v1/tickets/{id}` | 更新工单 | 工单创建者/管理员 |
| DELETE | `/api/v1/tickets/{id}` | 删除工单 | 管理员 |
| POST | `/api/v1/tickets/{id}/assign` | 分配工单 | 管理员 |
| POST | `/api/v1/tickets/{id}/close` | 关闭工单 | 工单处理人/管理员 |
| POST | `/api/v1/tickets/{id}/reopen` | 重开工单 | 管理员 |

---

## 架构设计

### 分层架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (接口层)                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │  Auth    │ │  User    │ │  Ticket  │ │  Role    │       │
│  │  Router  │ │  Router  │ │  Router  │ │  Router  │       │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
└───────┼────────────┼────────────┼────────────┼──────────────┘
        │            │            │            │
        └────────────┴────────────┴────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   Service Layer (业务逻辑层)                  │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │ Auth Service │ │ User Service │ │Ticket Service│        │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘        │
└─────────┼────────────────┼────────────────┼─────────────────┘
          │                │                │
          └────────────────┴────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                      DAL Layer (数据访问层)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │ Base DAL │ │ User DAL │ │Ticket DAL│ │ Role DAL │       │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
└───────┼────────────┼────────────┼────────────┼──────────────┘
        │            │            │            │
        └────────────┴────────────┴────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    Model Layer (数据模型层)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │   User   │ │  Ticket  │ │   Role   │ │UserRole  │       │
│  │  Model   │ │  Model   │ │  Model   │ │  Model   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└─────────────────────────────────────────────────────────────┘
                           │
                    ┌──────┴──────┐
                    │             │
              ┌─────▼─────┐ ┌─────▼─────┐
              │   MySQL   │ │   Redis   │
              └───────────┘ └───────────┘
```

### 各层职责

| 层级 | 职责 | 示例文件 |
|------|------|----------|
| **API Layer** | 接收 HTTP 请求，参数校验，调用 Service，返回响应 | `api/v1/endpoints/auth.py` |
| **Service Layer** | 业务逻辑处理，事务管理，协调多个 DAL 操作 | `service/auth_service.py` |
| **DAL Layer** | 数据访问对象，执行 CRUD 操作，处理数据库细节 | `dal/user_dal.py` |
| **Model Layer** | 定义数据库模型，表结构和关系 | `model/db_model/user.py` |

---

## 核心面试考点

### 1. 分层架构设计

**考点解析**: 
- 为什么需要分层架构？关注点分离，便于维护和测试
- 各层之间如何通信？通过 DTO (Data Transfer Object) 传递数据
- 层与层之间的依赖关系？上层依赖下层，禁止反向依赖

**优点**:
- 职责清晰，便于单元测试
- 易于替换实现（如更换数据库）
- 业务逻辑与框架解耦

### 2. RBAC 权限模型

**考点解析**:
- RBAC (Role-Based Access Control) 基于角色的访问控制
- 用户-角色-权限三元关系
- 支持角色继承和权限组合

**本项目实现**:
```python
# 用户与角色多对多关系
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('role_id', ForeignKey('roles.id'), primary_key=True)
)
```

### 3. JWT 双 Token 机制

**考点解析**:
- **Access Token**: 短期有效（默认2小时），用于访问受保护资源
- **Refresh Token**: 长期有效（默认7天），用于获取新的 Access Token
- **优点**: 减少 Access Token 泄露风险，支持无感刷新

**工作流程**:
```
1. 登录 → 返回 Access Token + Refresh Token
2. 请求API → 携带 Access Token
3. Access Token 过期 → 使用 Refresh Token 获取新的 Access Token
4. Refresh Token 过期 → 需要重新登录
```

---

## 常见问题

### 1. 数据库连接失败

**现象**: 应用启动时提示数据库连接错误

**解决方案**:
```bash
# 检查 MySQL 容器是否运行
docker-compose ps mysql

# 查看 MySQL 日志
docker-compose logs mysql

# 检查环境变量配置
cat .env | grep MYSQL

# 确认数据库已创建
docker-compose exec mysql mysql -uroot -p -e "SHOW DATABASES;"
```

### 2. Redis 连接失败

**现象**: 应用启动时提示 Redis 连接错误

**解决方案**:
```bash
# 检查 Redis 容器状态
docker-compose ps redis

# 测试 Redis 连接
docker-compose exec redis redis-cli -a <password> ping

# 检查 Redis 密码配置
# 确保 .env 中的 REDIS_PASSWORD 与 docker-compose.yml 一致
```

### 3. 权限不足 (403 Forbidden)

**现象**: 调用 API 时返回 403 错误

**原因与解决**:
- **Token 无效**: 重新登录获取新 Token
- **权限不足**: 检查用户角色是否拥有该权限
- **Token 过期**: 使用 Refresh Token 刷新或使用新 Token

### 4. Token 过期

**现象**: 返回 401 Unauthorized，提示 Token 过期

**解决方案**:
```python
# 客户端实现自动刷新逻辑
async def request_with_refresh(url, token, refresh_token):
    response = await request(url, token)
    if response.status == 401 and "token_expired" in response.text:
        # 刷新 Token
        new_token = await refresh_access_token(refresh_token)
        # 重试请求
        response = await request(url, new_token)
    return response
```

---

## 目录结构

```
ticket_system_mvp/
├── api/                          # API 接口层
│   ├── __init__.py
│   ├── deps/                     # 依赖注入
│   │   └── auth.py              # 认证依赖
│   └── v1/                       # API 版本 v1
│       ├── __init__.py
│       ├── endpoints/            # 端点实现
│       │   ├── auth.py          # 认证接口
│       │   ├── user.py          # 用户接口
│       │   ├── ticket.py        # 工单接口
│       │   └── role.py          # 角色接口
│       └── api.py               # 路由聚合
│
├── core/                         # 核心模块
│   ├── __init__.py
│   ├── config.py                # 配置管理
│   ├── constants.py             # 常量定义
│   ├── exception.py             # 自定义异常
│   ├── handler.py               # 全局异常处理
│   ├── response.py              # 统一响应封装
│   └── security.py              # 安全工具 (JWT, 密码)
│
├── dal/                          # 数据访问层 (Data Access Layer)
│   ├── __init__.py
│   ├── base_dal.py              # DAL 基类
│   ├── user_dal.py              # 用户数据访问
│   ├── ticket_dal.py            # 工单数据访问
│   └── role_dal.py              # 角色数据访问
│
├── db/                           # 数据库相关
│   ├── __init__.py
│   ├── base.py                  # 基础模型类
│   └── session.py               # 会话管理
│
├── model/                        # 数据模型层
│   ├── __init__.py
│   ├── db_model/                # 数据库模型
│   │   ├── __init__.py
│   │   ├── user.py              # 用户模型
│   │   ├── ticket.py            # 工单模型
│   │   ├── role.py              # 角色模型
│   │   └── user_role.py         # 用户角色关联
│   └── schema/                  # Pydantic 模型
│       ├── __init__.py
│       ├── user.py              # 用户 Schema
│       ├── ticket.py            # 工单 Schema
│       └── auth.py              # 认证 Schema
│
├── service/                      # 业务逻辑层
│   ├── __init__.py
│   ├── auth_service.py          # 认证服务
│   ├── user_service.py          # 用户服务
│   ├── ticket_service.py        # 工单服务
│   └── role_service.py          # 角色服务
│
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── conftest.py              # 测试配置
│   ├── test_auth.py             # 认证测试
│   ├── test_user.py             # 用户测试
│   └── test_ticket.py           # 工单测试
│
├── alembic/                      # 数据库迁移
│   ├── versions/                # 迁移版本
│   └── env.py                   # 迁移环境配置
│
├── .env.example                  # 环境变量示例
├── .gitignore                    # Git 忽略文件
├── .dockerignore                 # Docker 忽略文件
├── alembic.ini                   # Alembic 配置
├── docker-compose.yml            # Docker Compose 配置
├── Dockerfile                    # Docker 镜像构建
├── main.py                       # 应用入口
├── README.md                     # 项目文档
└── requirements.txt              # Python 依赖
```

---

## 开发规范

### 代码风格

- 遵循 **PEP 8** 代码规范
- 使用 **Black** 进行代码格式化
- 使用 **isort** 管理导入排序

### 提交规范

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
style: 代码格式（不影响功能）
refactor: 代码重构
test: 测试相关
chore: 构建/工具相关
```

---

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 许可证

本项目基于 MIT 许可证开源 - 详见 [LICENSE](LICENSE) 文件

---

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。

<p align="center">
  <strong>Built with FastAPI</strong>
</p>
