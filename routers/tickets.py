from fastapi import APIRouter, HTTPException
from models.customer import CustomerCreate, CustomerResponse
from models.responses import ServiceTypeResponse, TicketPositionResponse
from services.queue_manager import QueueManager
from typing import List

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])
queue_manager = QueueManager()


@router.post("", response_model=CustomerResponse)
async def create_ticket(customer_data: CustomerCreate):
    """Register new customer and generate ticket (for iOS app)"""
    # Validate service type
    if customer_data.service_type not in queue_manager.get_available_service_types():
        raise HTTPException(status_code=400, detail="Invalid service type")
    
    customer = queue_manager.register_customer(
        name=customer_data.name,
        service_type=customer_data.service_type
    )
    
    # Get queue position
    position_data = queue_manager.get_ticket_position(customer.ticket_number)
    queue_position = position_data["position"] if position_data else 0
    estimated_wait = position_data["estimated_wait_minutes"] if position_data else 0
    
    return CustomerResponse(
        ticket_number=customer.ticket_number,
        name=customer.name,
        service_type=customer.service_type,
        estimated_wait_minutes=estimated_wait,
        queue_position=queue_position,
        arrival_time=customer.arrival_time,
        status=customer.status
    )


@router.get("/{ticket_number}")
async def get_ticket_status(ticket_number: int):
    """Get ticket status and details"""
    customer = queue_manager.get_customer_by_ticket(ticket_number)
    
    if not customer:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    position_data = queue_manager.get_ticket_position(ticket_number)
    
    return {
        "ticket_number": customer.ticket_number,
        "name": customer.name,
        "service_type": customer.service_type,
        "status": customer.status.value,
        "arrival_time": customer.arrival_time,
        "waiting_time_minutes": customer.get_waiting_time_minutes(),
        "queue_position": position_data["position"] if position_data else None,
        "estimated_wait_minutes": position_data["estimated_wait_minutes"] if position_data else None
    }


@router.get("/{ticket_number}/position", response_model=TicketPositionResponse)
async def get_ticket_position(ticket_number: int):
    """Get customer's position in queue"""
    position_data = queue_manager.get_ticket_position(ticket_number)
    
    if not position_data:
        raise HTTPException(status_code=404, detail="Ticket not found in queue")
    
    return TicketPositionResponse(
        ticket_number=ticket_number,
        position=position_data["position"],
        estimated_wait_minutes=position_data["estimated_wait_minutes"],
        status=position_data["status"]
    )
