from pydantic import BaseModel
from typing import List, Dict, Any


class ServiceTypeResponse(BaseModel):
    service_type: str
    description: str
    available_counters: int


class NowServingItem(BaseModel):
    ticket_number: int
    counter_name: str
    service_type: str
    counter_id: int


class NextInQueueItem(BaseModel):
    ticket_number: int
    service_type: str
    estimated_wait_minutes: int


class DisplayStatusResponse(BaseModel):
    now_serving: List[NowServingItem]
    next_in_queue: List[NextInQueueItem]
    total_waiting: int


class QueueStatistics(BaseModel):
    total_waiting: int
    total_served: int
    average_service_time: float
    average_waiting_time: float


class TicketPositionResponse(BaseModel):
    ticket_number: int
    position: int
    estimated_wait_minutes: int
    status: str


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    total_customers: int
    active_counters: int
