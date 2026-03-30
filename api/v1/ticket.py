"""
工单相关API路由
包含工单创建、查询、编辑、状态流转和删除等接口
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps.db import get_db
from api.deps.auth import get_current_active_user
from core.response import success_response, ResponseModel
from model.schema import (
    TicketCreate,
    TicketUpdate,
    TicketStatusUpdate,
    TicketResponse,
    TicketListResponse
)
from model.db_model import User

# 导入服务层
try:
    from service.ticket_service import ticket_service
    SERVICE_AVAILABLE = True
except ImportError:
    SERVICE_AVAILABLE = False

router = APIRouter(tags=["工单"])


@router.post(
    "",
    response_model=ResponseModel[TicketResponse],
    summary="创建工单",
    description="创建新的工单"
)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    创建工单接口
    
    - **title**: 工单标题，必填
    - **content**: 工单内容，必填
    - **priority**: 优先级，可选（low/medium/high/urgent）
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    new_ticket = await ticket_service.create_ticket(
        db=db,
        user_id=current_user.id,
        ticket_data=ticket_data
    )
    return success_response(
        data=new_ticket,
        message="工单创建成功"
    )


@router.get(
    "",
    response_model=ResponseModel[TicketListResponse],
    summary="获取工单列表",
    description="获取工单列表，支持分页和筛选"
)
async def get_tickets(
    status: Optional[str] = Query(None, description="工单状态筛选"),
    priority: Optional[str] = Query(None, description="优先级筛选"),
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工单列表接口
    
    - **status**: 工单状态筛选（pending/processing/resolved/closed）
    - **priority**: 优先级筛选（low/medium/high/urgent）
    - **skip**: 跳过数量（分页）
    - **limit**: 每页数量（分页）
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    tickets = await ticket_service.get_tickets(
        db=db,
        user_id=current_user.id,
        status=status,
        priority=priority,
        skip=skip,
        limit=limit
    )
    return success_response(
        data=tickets,
        message="获取成功"
    )


@router.get(
    "/{ticket_id}",
    response_model=ResponseModel[TicketResponse],
    summary="获取工单详情",
    description="获取指定工单的详细信息"
)
async def get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工单详情接口
    
    - **ticket_id**: 工单ID，必填
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    ticket = await ticket_service.get_ticket_by_id(
        db=db,
        ticket_id=ticket_id,
        user_id=current_user.id
    )
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    return success_response(
        data=ticket,
        message="获取成功"
    )


@router.put(
    "/{ticket_id}",
    response_model=ResponseModel[TicketResponse],
    summary="更新工单",
    description="更新工单信息"
)
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新工单接口
    
    - **ticket_id**: 工单ID，必填
    - **title**: 工单标题（可选）
    - **content**: 工单内容（可选）
    - **priority**: 优先级（可选）
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    updated_ticket = await ticket_service.update_ticket(
        db=db,
        ticket_id=ticket_id,
        user_id=current_user.id,
        ticket_data=ticket_data
    )
    return success_response(
        data=updated_ticket,
        message="工单更新成功"
    )


@router.patch(
    "/{ticket_id}/status",
    response_model=ResponseModel[TicketResponse],
    summary="更新工单状态",
    description="更新工单状态（状态流转）"
)
async def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新工单状态接口
    
    - **ticket_id**: 工单ID，必填
    - **status**: 新状态（pending/processing/resolved/closed），必填
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    updated_ticket = await ticket_service.update_ticket_status(
        db=db,
        ticket_id=ticket_id,
        user_id=current_user.id,
        new_status=status_data.status
    )
    return success_response(
        data=updated_ticket,
        message="状态更新成功"
    )


@router.delete(
    "/{ticket_id}",
    response_model=ResponseModel,
    summary="删除工单",
    description="删除指定工单"
)
async def delete_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除工单接口
    
    - **ticket_id**: 工单ID，必填
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    await ticket_service.delete_ticket(
        db=db,
        ticket_id=ticket_id,
        user_id=current_user.id
    )
    return success_response(
        message="工单删除成功"
    )
