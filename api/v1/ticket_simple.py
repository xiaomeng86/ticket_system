from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter(prefix="", tags=["tickets"])


class TicketCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"


class TicketUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None


class StatusUpdateRequest(BaseModel):
    status: str


class TicketResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: str
    created_at: str
    updated_at: str


mock_tickets = [
    {
        "id": 1,
        "title": "Fix login issue",
        "description": "Users are unable to login with correct credentials",
        "status": "open",
        "priority": "high",
        "created_at": "2024-01-01T10:00:00",
        "updated_at": "2024-01-01T10:00:00"
    },
    {
        "id": 2,
        "title": "Update documentation",
        "description": "Update API documentation for v2 endpoints",
        "status": "in_progress",
        "priority": "medium",
        "created_at": "2024-01-02T14:30:00",
        "updated_at": "2024-01-03T09:15:00"
    }
]


def get_current_time_str():
    return datetime.now().isoformat()


@router.post("/tickets", response_model=TicketResponse)
async def create_ticket(request: TicketCreateRequest):
    new_id = max([t["id"] for t in mock_tickets]) + 1 if mock_tickets else 1
    current_time = get_current_time_str()
    new_ticket = {
        "id": new_id,
        "title": request.title,
        "description": request.description,
        "status": "open",
        "priority": request.priority,
        "created_at": current_time,
        "updated_at": current_time
    }
    mock_tickets.append(new_ticket)
    return TicketResponse(**new_ticket)


@router.get("/tickets", response_model=List[TicketResponse])
async def get_tickets(status: Optional[str] = None, priority: Optional[str] = None):
    tickets = mock_tickets.copy()
    if status:
        tickets = [t for t in tickets if t["status"] == status]
    if priority:
        tickets = [t for t in tickets if t["priority"] == priority]
    return [TicketResponse(**t) for t in tickets]


@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int):
    ticket = next((t for t in mock_tickets if t["id"] == ticket_id), None)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketResponse(**ticket)


@router.put("/tickets/{ticket_id}", response_model=TicketResponse)
async def update_ticket(ticket_id: int, request: TicketUpdateRequest):
    ticket = next((t for t in mock_tickets if t["id"] == ticket_id), None)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if request.title is not None:
        ticket["title"] = request.title
    if request.description is not None:
        ticket["description"] = request.description
    if request.priority is not None:
        ticket["priority"] = request.priority
    ticket["updated_at"] = get_current_time_str()
    
    return TicketResponse(**ticket)


@router.patch("/tickets/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(ticket_id: int, request: StatusUpdateRequest):
    ticket = next((t for t in mock_tickets if t["id"] == ticket_id), None)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    ticket["status"] = request.status
    ticket["updated_at"] = get_current_time_str()
    
    return TicketResponse(**ticket)


@router.delete("/tickets/{ticket_id}", response_model=dict)
async def delete_ticket(ticket_id: int):
    global mock_tickets
    ticket_index = next((i for i, t in enumerate(mock_tickets) if t["id"] == ticket_id), None)
    if ticket_index is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    mock_tickets.pop(ticket_index)
    return {
        "success": True,
        "message": "Ticket deleted successfully"
    }
