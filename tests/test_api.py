"""
FastAPI工单系统单元测试

测试模块：认证接口和工单接口
测试框架：pytest + pytest-asyncio
测试客户端：FastAPI TestClient + httpx.AsyncClient
"""
import pytest
import pytest_asyncio
from datetime import datetime, timedelta
from typing import AsyncGenerator, Dict, Any, Optional
from unittest.mock import Mock, AsyncMock, patch
import uuid

from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext
from jose import jwt, JWTError

# 导入项目模块
from main import app as fastapi_app
from model.db_model.base import Base
from model.db_model.user import User
from model.db_model.ticket import Ticket
from model.schema.auth_schema import RegisterRequest, LoginRequest, TokenResponse
from model.schema.user_schema import UserCreate, UserResponse
from model.schema.ticket_schema import (
    TicketCreate, TicketUpdate, TicketStatusUpdate, 
    TicketResponse, TicketStatus, TicketPriority
)
from service.auth_service import AuthService
from service.user_service import UserService
from service.ticket_service import TicketService
from service.role_service import role_service
from dal.user_dal import UserDAL
from dal.ticket_dal import TicketDAL
from dal.role_dal import RoleDAL
from exceptions.business_exception import BusinessException


# =============================================================================
# 测试配置
# =============================================================================

# 使用SQLite内存数据库进行测试
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT配置（应与项目配置一致）
SECRET_KEY = "test-secret-key-for-unit-testing-only-not-for-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


# =============================================================================
# 数据库Fixtures
# =============================================================================

@pytest.fixture(scope="session")
def event_loop():
    """创建session级别的事件循环"""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """创建测试数据库引擎（session级别）"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
    )
    
    # 创建所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # 清理：删除所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    为每个测试函数提供独立的数据库会话
    
    每个测试使用独立的事务，测试完成后回滚，保证测试数据隔离
    """
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with async_session() as session:
        async with session.begin():
            yield session
        # 测试结束后自动回滚


@pytest.fixture
def test_client() -> TestClient:
    """
    创建FastAPI同步测试客户端
    
    用于测试同步API端点
    """
    with TestClient(fastapi_app) as client:
        yield client


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """
    创建异步HTTP客户端
    
    用于测试异步API端点
    """
    async with AsyncClient(
        transport=ASGITransport(app=fastapi_app),
        base_url="http://test"
    ) as client:
        yield client


# =============================================================================
# 测试数据Fixtures
# =============================================================================

@pytest.fixture
def test_user_data() -> Dict[str, str]:
    """测试用户基础数据"""
    unique_id = uuid.uuid4().hex[:8]
    return {
        "email": f"test_user_{unique_id}@example.com",
        "username": f"testuser_{unique_id}",
        "password": "TestPass123!"
    }


@pytest.fixture
def test_admin_data() -> Dict[str, str]:
    """测试管理员数据"""
    unique_id = uuid.uuid4().hex[:8]
    return {
        "email": f"admin_{unique_id}@example.com",
        "username": f"admin_{unique_id}",
        "password": "AdminPass123!"
    }


@pytest.fixture
def test_ticket_data() -> Dict[str, Any]:
    """测试工单基础数据"""
    return {
        "title": "测试工单标题",
        "content": "这是一个测试工单的内容描述，用于单元测试。",
        "priority": TicketPriority.MEDIUM.value,
        "category_id": 1
    }


@pytest.fixture
def mock_user() -> Dict[str, Any]:
    """模拟已存在的用户数据"""
    return {
        "id": 1,
        "email": "existing@example.com",
        "username": "existing_user",
        "password_hash": pwd_context.hash("Password123!"),
        "is_active": True,
        "roles": ["user"]
    }


@pytest.fixture
def mock_admin() -> Dict[str, Any]:
    """模拟管理员用户数据"""
    return {
        "id": 2,
        "email": "admin@example.com",
        "username": "admin_user",
        "password_hash": pwd_context.hash("AdminPass123!"),
        "is_active": True,
        "roles": ["admin"]
    }


@pytest.fixture
def mock_ticket() -> Dict[str, Any]:
    """模拟工单数据"""
    return {
        "id": 1,
        "title": "测试工单",
        "content": "测试内容",
        "status": TicketStatus.OPEN.value,
        "priority": TicketPriority.MEDIUM.value,
        "user_id": 1,
        "assignee_id": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


# =============================================================================
# Token生成Fixtures
# =============================================================================

@pytest.fixture
def create_access_token():
    """创建访问Token的辅助函数"""
    def _create_token(user_id: int, roles: list = None) -> str:
        now = datetime.utcnow()
        expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        payload = {
            "sub": str(user_id),
            "type": "access",
            "roles": roles or ["user"],
            "iat": now,
            "exp": expire
        }
        
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    return _create_token


@pytest.fixture
def create_refresh_token():
    """创建刷新Token的辅助函数"""
    def _create_token(user_id: int) -> str:
        now = datetime.utcnow()
        expire = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        payload = {
            "sub": str(user_id),
            "type": "refresh",
            "iat": now,
            "exp": expire,
            "jti": str(uuid.uuid4())
        }
        
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    return _create_token


@pytest.fixture
def auth_headers(create_access_token):
    """创建认证请求头"""
    def _get_headers(user_id: int = 1, roles: list = None):
        token = create_access_token(user_id, roles)
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    return _get_headers


# =============================================================================
# 认证接口测试
# =============================================================================

class TestAuthEndpoints:
    """认证接口测试类"""
    
    @pytest.mark.asyncio
    async def test_register_success(
        self, 
        async_client: AsyncClient, 
        test_user_data: Dict[str, str],
        monkeypatch
    ):
        """
        测试用户注册成功
        
        场景：新用户使用有效信息注册
        预期：返回201状态码，用户信息正确
        """
        # Mock用户服务
        mock_user_service = AsyncMock()
        mock_user_service.register.return_value = {
            "id": 1,
            "email": test_user_data["email"],
            "username": test_user_data["username"],
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
            "roles": ["user"]
        }
        
        with patch("service.user_service.user_service", mock_user_service):
            response = await async_client.post(
                "/api/v1/auth/register",
                json=test_user_data
            )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert data["is_active"] is True
        assert "id" in data
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(
        self, 
        async_client: AsyncClient,
        test_user_data: Dict[str, str],
        monkeypatch
    ):
        """
        测试重复邮箱注册
        
        场景：使用已存在的邮箱注册
        预期：返回409状态码，错误信息正确
        """
        mock_user_service = AsyncMock()
        mock_user_service.register.side_effect = BusinessException(
            message="该邮箱已被注册",
            code="EMAIL_EXISTS"
        )
        
        with patch("service.user_service.user_service", mock_user_service):
            response = await async_client.post(
                "/api/v1/auth/register",
                json=test_user_data
            )
        
        assert response.status_code == status.HTTP_409_CONFLICT
        data = response.json()
        assert "detail" in data
        assert "邮箱" in data["detail"] or "EMAIL_EXISTS" in data["detail"]
    
    @pytest.mark.asyncio
    async def test_login_success(
        self,
        async_client: AsyncClient,
        test_user_data: Dict[str, str],
        monkeypatch
    ):
        """
        测试用户登录成功
        
        场景：使用正确的邮箱和密码登录
        预期：返回200状态码，包含access_token和refresh_token
        """
        mock_auth_service = AsyncMock()
        mock_auth_service.login.return_value = (
            "mock_access_token",
            "mock_refresh_token",
            {
                "id": 1,
                "email": test_user_data["email"],
                "username": test_user_data["username"],
                "roles": ["user"]
            }
        )
        
        with patch("service.auth_service.auth_service", mock_auth_service):
            response = await async_client.post(
                "/api/v1/auth/login",
                json={
                    "email": test_user_data["email"],
                    "password": test_user_data["password"]
                }
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(
        self,
        async_client: AsyncClient,
        test_user_data: Dict[str, str],
        monkeypatch
    ):
        """
        测试密码错误
        
        场景：使用错误的密码登录
        预期：返回401状态码，认证失败
        """
        mock_auth_service = AsyncMock()
        mock_auth_service.login.side_effect = BusinessException(
            message="邮箱或密码错误",
            code="INVALID_CREDENTIALS"
        )
        
        with patch("service.auth_service.auth_service", mock_auth_service):
            response = await async_client.post(
                "/api/v1/auth/login",
                json={
                    "email": test_user_data["email"],
                    "password": "wrong_password"
                }
            )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "detail" in data
    
    @pytest.mark.asyncio
    async def test_refresh_token(
        self,
        async_client: AsyncClient,
        create_refresh_token,
        monkeypatch
    ):
        """
        测试刷新Token
        
        场景：使用有效的refresh_token获取新的access_token
        预期：返回200状态码，包含新的token
        """
        refresh_token = create_refresh_token(user_id=1)
        
        mock_auth_service = AsyncMock()
        mock_auth_service.refresh_token.return_value = (
            "new_access_token",
            "new_refresh_token"
        )
        
        with patch("service.auth_service.auth_service", mock_auth_service):
            response = await async_client.post(
                "/api/v1/auth/refresh",
                json={"refresh_token": refresh_token}
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    @pytest.mark.asyncio
    async def test_get_current_user(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试获取当前用户信息
        
        场景：已认证用户请求自己的信息
        预期：返回200状态码，用户信息完整
        """
        mock_user_service = AsyncMock()
        mock_user_service.get_user_info.return_value = {
            "id": 1,
            "email": "test@example.com",
            "username": "testuser",
            "is_active": True,
            "created_at": datetime.utcnow().isoformat(),
            "roles": ["user"],
            "permissions": ["ticket:read", "ticket:create"]
        }
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.user_service.user_service", mock_user_service):
            response = await async_client.get(
                "/api/v1/users/me",
                headers=headers
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == 1
        assert data["email"] == "test@example.com"
        assert "roles" in data
        assert "permissions" in data


# =============================================================================
# 工单接口测试
# =============================================================================

class TestTicketEndpoints:
    """工单接口测试类"""
    
    @pytest.mark.asyncio
    async def test_create_ticket(
        self,
        async_client: AsyncClient,
        test_ticket_data: Dict[str, Any],
        auth_headers,
        monkeypatch
    ):
        """
        测试创建工单
        
        场景：认证用户创建新工单
        预期：返回201状态码，工单信息正确
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.create_ticket.return_value = {
            **test_ticket_data,
            "id": 1,
            "user_id": 1,
            "status": TicketStatus.OPEN.value,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.post(
                "/api/v1/tickets",
                json=test_ticket_data,
                headers=headers
            )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == test_ticket_data["title"]
        assert data["content"] == test_ticket_data["content"]
        assert data["status"] == TicketStatus.OPEN.value
        assert "id" in data
    
    @pytest.mark.asyncio
    async def test_get_ticket_list(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试获取工单列表
        
        场景：认证用户查询工单列表
        预期：返回200状态码，分页数据正确
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.list_tickets.return_value = {
            "items": [
                {
                    "id": 1,
                    "title": "工单1",
                    "status": TicketStatus.OPEN.value,
                    "priority": TicketPriority.HIGH.value,
                    "user_id": 1,
                    "created_at": datetime.utcnow().isoformat()
                },
                {
                    "id": 2,
                    "title": "工单2",
                    "status": TicketStatus.IN_PROGRESS.value,
                    "priority": TicketPriority.MEDIUM.value,
                    "user_id": 1,
                    "created_at": datetime.utcnow().isoformat()
                }
            ],
            "total": 2,
            "page": 1,
            "page_size": 20,
            "pages": 1
        }
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.get(
                "/api/v1/tickets?page=1&page_size=20",
                headers=headers
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert "pagination" in data
        assert len(data["items"]) == 2
        assert data["pagination"]["total"] == 2
    
    @pytest.mark.asyncio
    async def test_get_ticket_detail(
        self,
        async_client: AsyncClient,
        mock_ticket: Dict[str, Any],
        auth_headers,
        monkeypatch
    ):
        """
        测试获取工单详情
        
        场景：认证用户查看指定工单详情
        预期：返回200状态码，工单详情完整
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.get_ticket_detail.return_value = {
            **mock_ticket,
            "replies": []
        }
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.get(
                "/api/v1/tickets/1",
                headers=headers
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == 1
        assert data["title"] == mock_ticket["title"]
        assert "replies" in data
    
    @pytest.mark.asyncio
    async def test_update_ticket(
        self,
        async_client: AsyncClient,
        mock_ticket: Dict[str, Any],
        auth_headers,
        monkeypatch
    ):
        """
        测试更新工单
        
        场景：用户更新自己的工单信息
        预期：返回200状态码，更新成功
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.update_ticket.return_value = {
            **mock_ticket,
            "title": "更新后的标题",
            "updated_at": datetime.utcnow().isoformat()
        }
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        update_data = {"title": "更新后的标题"}
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.patch(
                "/api/v1/tickets/1",
                json=update_data,
                headers=headers
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == "更新后的标题"
    
    @pytest.mark.asyncio
    async def test_update_ticket_status(
        self,
        async_client: AsyncClient,
        mock_ticket: Dict[str, Any],
        auth_headers,
        monkeypatch
    ):
        """
        测试状态流转
        
        场景：管理员更新工单状态
        预期：返回200状态码，状态变更正确
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.update_status.return_value = {
            "id": 1,
            "status": TicketStatus.IN_PROGRESS.value,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        headers = auth_headers(user_id=2, roles=["admin"])
        
        status_update = {
            "status": TicketStatus.IN_PROGRESS.value,
            "comment": "开始处理此工单"
        }
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.patch(
                "/api/v1/tickets/1/status",
                json=status_update,
                headers=headers
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == TicketStatus.IN_PROGRESS.value
    
    @pytest.mark.asyncio
    async def test_delete_ticket(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试删除工单
        
        场景：用户删除自己的工单（软删除）
        预期：返回204状态码，删除成功
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.delete_ticket.return_value = True
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.delete(
                "/api/v1/tickets/1",
                headers=headers
            )
        
        assert response.status_code == status.HTTP_204_NO_CONTENT


# =============================================================================
# 权限测试
# =============================================================================

class TestPermissionControl:
    """权限控制测试类"""
    
    @pytest.mark.asyncio
    async def test_access_without_auth(
        self,
        async_client: AsyncClient,
        test_ticket_data: Dict[str, Any]
    ):
        """
        测试未认证访问
        
        场景：未提供认证信息访问受保护接口
        预期：返回401状态码
        """
        response = await async_client.post(
            "/api/v1/tickets",
            json=test_ticket_data
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    @pytest.mark.asyncio
    async def test_access_with_invalid_token(
        self,
        async_client: AsyncClient,
        test_ticket_data: Dict[str, Any]
    ):
        """
        测试无效Token访问
        
        场景：使用无效或过期的Token访问接口
        预期：返回401或403状态码
        """
        headers = {
            "Authorization": "Bearer invalid_token_here",
            "Content-Type": "application/json"
        }
        
        response = await async_client.post(
            "/api/v1/tickets",
            json=test_ticket_data,
            headers=headers
        )
        
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
    
    @pytest.mark.asyncio
    async def test_user_access_others_ticket(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试用户访问他人工单
        
        场景：普通用户尝试访问不属于自己的工单
        预期：返回403状态码
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.get_ticket_detail.side_effect = BusinessException(
            message="无权查看此工单",
            code="PERMISSION_DENIED"
        )
        
        headers = auth_headers(user_id=999, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.get(
                "/api/v1/tickets/1",
                headers=headers
            )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


# =============================================================================
# 边界条件测试
# =============================================================================

class TestEdgeCases:
    """边界条件测试类"""
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("invalid_data,expected_error", [
        ({"email": "invalid_email", "password": "123", "username": "ab"}, "validation_error"),
        ({"email": "", "password": "", "username": ""}, "validation_error"),
        ({"password": "nodigitpassword", "email": "test@test.com", "username": "testuser"}, "validation_error"),
    ])
    async def test_register_validation(
        self,
        async_client: AsyncClient,
        invalid_data: Dict[str, str],
        expected_error: str
    ):
        """
        测试注册参数验证
        
        场景：使用各种无效参数注册
        预期：返回422状态码（验证错误）
        """
        response = await async_client.post(
            "/api/v1/auth/register",
            json=invalid_data
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("ticket_data,expected_status", [
        ({"title": "a", "content": "有效内容描述"}, 422),  # 标题太短
        ({"title": "有效标题", "content": "短"}, 422),  # 内容太短
        ({"title": "", "content": ""}, 422),  # 空值
    ])
    async def test_create_ticket_validation(
        self,
        async_client: AsyncClient,
        auth_headers,
        ticket_data: Dict[str, str],
        expected_status: int
    ):
        """
        测试创建工单参数验证
        
        场景：使用各种无效参数创建工单
        预期：返回422状态码
        """
        headers = auth_headers(user_id=1)
        
        response = await async_client.post(
            "/api/v1/tickets",
            json=ticket_data,
            headers=headers
        )
        
        assert response.status_code == expected_status
    
    @pytest.mark.asyncio
    async def test_update_nonexistent_ticket(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试更新不存在的工单
        
        场景：尝试更新不存在的工单ID
        预期：返回404状态码
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.update_ticket.side_effect = BusinessException(
            message="工单不存在",
            code="TICKET_NOT_FOUND"
        )
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.patch(
                "/api/v1/tickets/99999",
                json={"title": "新标题"},
                headers=headers
            )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_invalid_status_transition(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试无效状态流转
        
        场景：尝试执行不允许的状态变更
        预期：返回400状态码
        """
        mock_ticket_service = AsyncMock()
        mock_ticket_service.update_status.side_effect = BusinessException(
            message="不允许从 open 变更为 closed",
            code="STATUS_TRANSITION_NOT_ALLOWED"
        )
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        with patch("service.ticket_service.ticket_service", mock_ticket_service):
            response = await async_client.patch(
                "/api/v1/tickets/1/status",
                json={"status": TicketStatus.CLOSED.value},
                headers=headers
            )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# =============================================================================
# 性能测试（可选）
# =============================================================================

class TestPerformance:
    """性能测试类"""
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_concurrent_ticket_creation(
        self,
        async_client: AsyncClient,
        auth_headers,
        monkeypatch
    ):
        """
        测试并发创建工单
        
        场景：模拟多个并发请求创建工单
        预期：所有请求都成功处理
        """
        import asyncio
        
        mock_ticket_service = AsyncMock()
        counter = 0
        
        async def mock_create(*args, **kwargs):
            nonlocal counter
            counter += 1
            return {
                "id": counter,
                "title": kwargs.get("title", "测试"),
                "status": TicketStatus.OPEN.value,
                "user_id": 1
            }
        
        mock_ticket_service.create_ticket.side_effect = mock_create
        
        headers = auth_headers(user_id=1, roles=["user"])
        
        async def create_ticket(index: int):
            with patch("service.ticket_service.ticket_service", mock_ticket_service):
                return await async_client.post(
                    "/api/v1/tickets",
                    json={
                        "title": f"并发工单 {index}",
                        "content": f"并发测试内容 {index}"
                    },
                    headers=headers
                )
        
        # 并发创建10个工单
        tasks = [create_ticket(i) for i in range(10)]
        responses = await asyncio.gather(*tasks)
        
        # 验证所有请求都成功
        for response in responses:
            assert response.status_code == status.HTTP_201_CREATED
        
        # 验证每个工单都有唯一ID
        ids = [r.json()["id"] for r in responses]
        assert len(set(ids)) == 10


# =============================================================================
# 测试辅助函数
# =============================================================================

@pytest.fixture
def cleanup_test_data():
    """
    测试数据清理fixture
    
    用于在测试结束后清理测试数据
    """
    created_items = []
    
    yield created_items
    
    # 测试结束后清理
    # 这里可以添加数据库清理逻辑
    created_items.clear()


def pytest_configure(config):
    """pytest配置"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )


# =============================================================================
# 主入口（用于直接运行测试）
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
