from typing import Dict, List, Optional
from collections import deque
from datetime import datetime, timezone
from models.customer import Customer, CustomerStatus
from models.counter import ServiceCounter


class QueueManager:
    _instance = None

    # Service types
    SERVICE_REGISTRATION = "Registration"
    SERVICE_FINANCE = "Finance"
    SERVICE_ADVISING = "Academic Advising"
    SERVICE_GENERAL = "General Inquiry"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(QueueManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        self.service_counters: Dict[int, ServiceCounter] = {}
        self.counter_queues: Dict[int, deque] = {}
        self.all_customers: List[Customer] = []
        self.ticket_number_generator = 1000
        self.service_type_counters: Dict[str, List[int]] = {}
        
        self._initialize_counters()
        self._initialized = True

    def _initialize_counters(self):
        """Initialize default service counters"""
        counters = [
            (1, "Registration Counter 1", self.SERVICE_REGISTRATION),
            (2, "Registration Counter 2", self.SERVICE_REGISTRATION),
            (3, "Finance Counter 1", self.SERVICE_FINANCE),
            (4, "Finance Counter 2", self.SERVICE_FINANCE),
            (5, "Advising Counter 1", self.SERVICE_ADVISING),
            (6, "General Inquiry", self.SERVICE_GENERAL),
        ]
        
        for counter_id, name, service_type in counters:
            self.add_service_counter(counter_id, name, service_type)

    def add_service_counter(self, counter_id: int, counter_name: str, service_type: str):
        """Add a new service counter"""
        counter = ServiceCounter(
            counter_id=counter_id,
            counter_name=counter_name,
            service_type=service_type
        )
        self.service_counters[counter_id] = counter
        self.counter_queues[counter_id] = deque()
        
        if service_type not in self.service_type_counters:
            self.service_type_counters[service_type] = []
        self.service_type_counters[service_type].append(counter_id)

    def register_customer(self, name: str, service_type: str) -> Customer:
        """Register a new customer and add to appropriate queue"""
        ticket_number = self.ticket_number_generator
        self.ticket_number_generator += 1
        
        customer = Customer(
            ticket_number=ticket_number,
            name=name,
            service_type=service_type,
            arrival_time=datetime.now(timezone.utc)
        )
        
        # Find best counter
        counter_id = self._find_best_counter(service_type)
        
        if counter_id:
            self.counter_queues[counter_id].append(customer)
            self.service_counters[counter_id].queue_size += 1
            self.all_customers.append(customer)
        
        return customer

    def _find_best_counter(self, service_type: str) -> Optional[int]:
        """Find counter with shortest queue for service type"""
        counter_ids = self.service_type_counters.get(service_type)
        
        if not counter_ids:
            counter_ids = self.service_type_counters.get(self.SERVICE_GENERAL, [])
        
        if not counter_ids:
            return None
        
        # Find active counter with smallest queue
        best_counter_id = None
        min_queue_size = float('inf')
        
        for counter_id in counter_ids:
            counter = self.service_counters[counter_id]
            if counter.is_active and counter.queue_size < min_queue_size:
                min_queue_size = counter.queue_size
                best_counter_id = counter_id
        
        return best_counter_id

    def call_next_customer(self, counter_id: int) -> Optional[Customer]:
        """Call next customer for a counter"""
        if counter_id not in self.service_counters:
            return None
        
        counter = self.service_counters[counter_id]
        
        # If already serving someone, return current
        if counter.current_customer:
            return counter.current_customer
        
        # Get next from queue
        queue = self.counter_queues[counter_id]
        if not queue:
            return None
        
        customer = queue.popleft()
        customer.status = CustomerStatus.BEING_SERVED
        customer.service_start_time = datetime.now(timezone.utc)
        
        counter.current_customer = customer
        counter.queue_size -= 1
        
        return customer

    def complete_service(self, counter_id: int) -> bool:
        """Complete service for current customer"""
        if counter_id not in self.service_counters:
            return False
        
        counter = self.service_counters[counter_id]
        
        if not counter.current_customer:
            return False
        
        customer = counter.current_customer
        customer.service_end_time = datetime.now(timezone.utc)
        customer.status = CustomerStatus.COMPLETED
        
        service_duration = customer.get_service_duration_minutes()
        counter.customers_served += 1
        counter.total_service_time_minutes += service_duration
        counter.current_customer = None
        
        return True

    def defer_current_customer(self, counter_id: int) -> bool:
        """Defer current customer to back of queue"""
        if counter_id not in self.service_counters:
            return False
        
        counter = self.service_counters[counter_id]
        
        if not counter.current_customer:
            return False
        
        customer = counter.current_customer
        customer.status = CustomerStatus.WAITING
        customer.service_start_time = None
        
        self.counter_queues[counter_id].append(customer)
        counter.queue_size += 1
        counter.current_customer = None
        
        return True

    def cancel_ticket(self, ticket_number: int) -> bool:
        """Cancel a ticket"""
        # Check if currently being served
        for counter_id, counter in self.service_counters.items():
            if counter.current_customer and counter.current_customer.ticket_number == ticket_number:
                counter.current_customer.status = CustomerStatus.CANCELLED
                counter.current_customer = None
                return True
        
        # Check queues
        for counter_id, queue in self.counter_queues.items():
            for customer in queue:
                if customer.ticket_number == ticket_number:
                    customer.status = CustomerStatus.CANCELLED
                    queue.remove(customer)
                    self.service_counters[counter_id].queue_size -= 1
                    return True
        
        # Check all customers list
        for customer in self.all_customers:
            if customer.ticket_number == ticket_number:
                customer.status = CustomerStatus.CANCELLED
                return True
        
        return False

    def get_customer_by_ticket(self, ticket_number: int) -> Optional[Customer]:
        """Get customer by ticket number"""
        for customer in self.all_customers:
            if customer.ticket_number == ticket_number:
                return customer
        return None

    def get_all_counters(self) -> List[ServiceCounter]:
        """Get all service counters"""
        return list(self.service_counters.values())

    def get_waiting_customers(self) -> List[Customer]:
        """Get all waiting customers"""
        waiting = []
        for queue in self.counter_queues.values():
            waiting.extend(queue)
        return waiting

    def get_queue_statistics(self) -> Dict:
        """Get queue statistics"""
        total_waiting = sum(c.queue_size for c in self.service_counters.values())
        total_served = sum(c.customers_served for c in self.service_counters.values())
        total_service_time = sum(c.total_service_time_minutes for c in self.service_counters.values())
        
        avg_service_time = total_service_time / total_served if total_served > 0 else 0
        
        waiting_customers = self.get_waiting_customers()
        avg_waiting_time = (
            sum(c.get_waiting_time_minutes() for c in waiting_customers) / len(waiting_customers)
            if waiting_customers else 0
        )
        
        return {
            "total_waiting": total_waiting,
            "total_served": total_served,
            "average_service_time": avg_service_time,
            "average_waiting_time": avg_waiting_time
        }

    def get_display_status(self) -> Dict:
        """Get status for display screens"""
        now_serving = []
        next_in_queue = []
        
        for counter in self.service_counters.values():
            if counter.current_customer:
                now_serving.append({
                    "ticket_number": counter.current_customer.ticket_number,
                    "counter_name": counter.counter_name,
                    "service_type": counter.service_type,
                    "counter_id": counter.counter_id
                })
            
            queue = self.counter_queues[counter.counter_id]
            if queue:
                next_customer = queue[0]
                next_in_queue.append({
                    "ticket_number": next_customer.ticket_number,
                    "service_type": counter.service_type,
                    "estimated_wait_minutes": counter.get_estimated_wait_time()
                })
        
        return {
            "now_serving": now_serving,
            "next_in_queue": next_in_queue,
            "total_waiting": sum(c.queue_size for c in self.service_counters.values())
        }

    def get_ticket_position(self, ticket_number: int) -> Optional[Dict]:
        """Get position of ticket in queue"""
        for counter_id, queue in self.counter_queues.items():
            for position, customer in enumerate(queue, start=1):
                if customer.ticket_number == ticket_number:
                    counter = self.service_counters[counter_id]
                    return {
                        "position": position,
                        "estimated_wait_minutes": int(position * counter.get_average_service_time()),
                        "status": customer.status.value
                    }
        
        # Check if being served
        for counter in self.service_counters.values():
            if counter.current_customer and counter.current_customer.ticket_number == ticket_number:
                return {
                    "position": 0,
                    "estimated_wait_minutes": 0,
                    "status": CustomerStatus.BEING_SERVED.value
                }
        
        return None

    def reset_system(self):
        """Reset the entire system"""
        for counter_id in self.counter_queues:
            self.counter_queues[counter_id].clear()
        
        for counter in self.service_counters.values():
            counter.current_customer = None
            counter.queue_size = 0
            counter.customers_served = 0
            counter.total_service_time_minutes = 0
        
        self.all_customers.clear()
        self.ticket_number_generator = 1000

    def get_available_service_types(self) -> List[str]:
        """Get list of available service types"""
        return [
            self.SERVICE_REGISTRATION,
            self.SERVICE_FINANCE,
            self.SERVICE_ADVISING,
            self.SERVICE_GENERAL
        ]
