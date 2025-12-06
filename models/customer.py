from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional
from enum import Enum


class CustomerStatus(str, Enum):
    WAITING = "WAITING"
    BEING_SERVED = "BEING_SERVED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class Customer(BaseModel):
    ticket_number: int
    name: str
    service_type: str
    arrival_time: datetime
    service_start_time: Optional[datetime] = None
    service_end_time: Optional[datetime] = None
    status: CustomerStatus = CustomerStatus.WAITING

    def get_waiting_time_minutes(self) -> int:
        """Calculate waiting time in minutes"""
        if self.service_start_time:
            delta = self.service_start_time - self.arrival_time
        else:
            delta = datetime.now(timezone.utc) - self.arrival_time
        return int(delta.total_seconds() / 60)

    def get_service_duration_minutes(self) -> int:
        """Calculate service duration in minutes"""
        if self.service_start_time and self.service_end_time:
            delta = self.service_end_time - self.service_start_time
            return int(delta.total_seconds() / 60)
        return 0


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    service_type: str


class CustomerResponse(BaseModel):
    ticket_number: int
    name: str
    service_type: str
    estimated_wait_minutes: int
    queue_position: int
    arrival_time: datetime
    status: CustomerStatus
