from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from routers import tickets, display, admin
from ws_handlers.handlers import display_manager, admin_manager
from services.queue_manager import QueueManager
from models.responses import HealthResponse

app = FastAPI(
    title="SQMS API",
    description="Smart Queue Management System API for Al-Fayha College",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tickets.router)
app.include_router(display.router)
app.include_router(admin.router)

queue_manager = QueueManager()


@app.get("/")
async def root():
    return {
        "message": "SQMS API - Smart Queue Management System",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    counters = queue_manager.get_all_counters()
    active_counters = sum(1 for c in counters if c.is_active)
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        total_customers=len(queue_manager.all_customers),
        active_counters=active_counters
    )


@app.websocket("/ws/display")
async def websocket_display(websocket: WebSocket):
    """WebSocket for display screen real-time updates"""
    await display_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Send current status
            status = queue_manager.get_display_status()
            await websocket.send_json(status)
    except WebSocketDisconnect:
        display_manager.disconnect(websocket)


@app.websocket("/ws/admin")
async def websocket_admin(websocket: WebSocket):
    """WebSocket for admin dashboard real-time updates"""
    await admin_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Send statistics and counter info
            stats = queue_manager.get_queue_statistics()
            counters = [
                {
                    "counter_id": c.counter_id,
                    "counter_name": c.counter_name,
                    "queue_size": c.queue_size,
                    "current_customer": c.current_customer.dict() if c.current_customer else None
                }
                for c in queue_manager.get_all_counters()
            ]
            await websocket.send_json({
                "statistics": stats,
                "counters": counters
            })
    except WebSocketDisconnect:
        admin_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
