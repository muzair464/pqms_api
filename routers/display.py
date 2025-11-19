from fastapi import APIRouter
from models.responses import DisplayStatusResponse, NowServingItem, NextInQueueItem, ServiceTypeResponse
from services.queue_manager import QueueManager
from typing import List

router = APIRouter(prefix="/api/display", tags=["Display"])
queue_manager = QueueManager()


@router.get("/now-serving")
async def get_now_serving():
    """Get currently served customers (for Display Screen)"""
    status = queue_manager.get_display_status()
    return status["now_serving"]


@router.get("/queue-status", response_model=DisplayStatusResponse)
async def get_queue_status():
    """Get overall queue status for display screen"""
    status = queue_manager.get_display_status()
    
    now_serving = [
        NowServingItem(**item) for item in status["now_serving"]
    ]
    
    next_in_queue = [
        NextInQueueItem(**item) for item in status["next_in_queue"]
    ]
    
    return DisplayStatusResponse(
        now_serving=now_serving,
        next_in_queue=next_in_queue,
        total_waiting=status["total_waiting"]
    )


@router.get("/service-types", response_model=List[ServiceTypeResponse])
async def get_service_types():
    """Get available service types with counter info"""
    service_types = queue_manager.get_available_service_types()
    
    response = []
    for service_type in service_types:
        counters = queue_manager.service_type_counters.get(service_type, [])
        active_counters = sum(
            1 for cid in counters 
            if queue_manager.service_counters[cid].is_active
        )
        
        descriptions = {
            "Registration": "Student registration and enrollment services",
            "Finance": "Tuition payments and financial services",
            "Academic Advising": "Academic counseling and course planning",
            "General Inquiry": "General information and inquiries"
        }
        
        response.append(ServiceTypeResponse(
            service_type=service_type,
            description=descriptions.get(service_type, ""),
            available_counters=active_counters
        ))
    
    return response
