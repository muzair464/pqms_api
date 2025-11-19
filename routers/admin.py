from fastapi import APIRouter, HTTPException
from models.counter import CounterResponse
from models.responses import QueueStatistics
from models.customer import Customer, CustomerStatus
from services.queue_manager import QueueManager
from typing import List, Optional

router = APIRouter(prefix="/api/admin", tags=["Admin"])
queue_manager = QueueManager()


@router.get("/counters", response_model=List[CounterResponse])
async def get_all_counters():
    """Get all service counters with queue info"""
    counters = queue_manager.get_all_counters()
    
    response = []
    for counter in counters:
        response.append(CounterResponse(
            counter_id=counter.counter_id,
            counter_name=counter.counter_name,
            service_type=counter.service_type,
            is_active=counter.is_active,
            queue_size=counter.queue_size,
            customers_served=counter.customers_served,
            average_service_time=counter.get_average_service_time(),
            estimated_wait_time=counter.get_estimated_wait_time(),
            current_customer=counter.current_customer
        ))
    
    return response


@router.get("/customers")
async def get_all_customers(
    status: Optional[str] = None,
    service_type: Optional[str] = None
):
    """Get all customers with optional filters"""
    customers = queue_manager.all_customers
    
    # Filter by status
    if status:
        try:
            status_enum = CustomerStatus(status.upper())
            customers = [c for c in customers if c.status == status_enum]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")
    
    # Filter by service type
    if service_type:
        customers = [c for c in customers if c.service_type == service_type]
    
    return customers


@router.post("/counters/{counter_id}/call-next")
async def call_next_customer(counter_id: int):
    """Call next customer for a counter"""
    customer = queue_manager.call_next_customer(counter_id)
    
    if not customer:
        raise HTTPException(status_code=404, detail="No customers in queue")
    
    return {
        "message": "Customer called",
        "customer": customer
    }


@router.post("/counters/{counter_id}/complete")
async def complete_service(counter_id: int):
    """Complete service for current customer"""
    success = queue_manager.complete_service(counter_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="No customer being served")
    
    return {"message": "Service completed successfully"}


@router.post("/counters/{counter_id}/defer")
async def defer_customer(counter_id: int):
    """Defer current customer to back of queue"""
    success = queue_manager.defer_current_customer(counter_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="No customer to defer")
    
    return {"message": "Customer deferred to back of queue"}


@router.delete("/tickets/{ticket_number}")
async def cancel_ticket(ticket_number: int):
    """Cancel a ticket"""
    success = queue_manager.cancel_ticket(ticket_number)
    
    if not success:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return {"message": "Ticket cancelled successfully"}


@router.get("/statistics", response_model=QueueStatistics)
async def get_statistics():
    """Get queue statistics"""
    stats = queue_manager.get_queue_statistics()
    
    return QueueStatistics(
        total_waiting=stats["total_waiting"],
        total_served=stats["total_served"],
        average_service_time=stats["average_service_time"],
        average_waiting_time=stats["average_waiting_time"]
    )


@router.post("/reset")
async def reset_system():
    """Reset the entire system (clear all queues)"""
    queue_manager.reset_system()
    return {"message": "System reset successfully"}


@router.get("/waiting-customers")
async def get_waiting_customers():
    """Get all customers currently waiting"""
    return queue_manager.get_waiting_customers()
