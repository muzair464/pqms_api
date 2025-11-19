from pydantic import BaseModel
from typing import Optional, List
from .customer import Customer


class ServiceCounter(BaseModel):
    counter_id: int
    counter_name: str
    service_type: str
    is_active: bool = True
    customers_served: int = 0
    total_service_time_minutes: int = 0
    queue_size: int = 0
    current_customer: Optional[Customer] = None

    def get_average_service_time(self) -> float:
        """Get average service time in minutes"""
        if self.customers_served == 0:
            return 5.0  # Default 5 minutes
        return self.total_service_time_minutes / self.customers_served

    def get_estimated_wait_time(self) -> int:
        """Get estimated waiting time in minutes"""
        avg_time = self.get_average_service_time()
        return int(self.queue_size * avg_time)


class CounterResponse(BaseModel):
    counter_id: int
    counter_name: str
    service_type: str
    is_active: bool
    queue_size: int
    customers_served: int
    average_service_time: float
    estimated_wait_time: int
    current_customer: Optional[Customer] = None
