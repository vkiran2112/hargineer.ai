"""
Hargineer.AI Backend - Main Application
Simplified version for initial testing
"""
 
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
 
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.api import health, doctor, nurse, lab_tech
 
# Setup structured logging
setup_logging()
logger = logging.getLogger(__name__)
 
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown events"""
    # Startup
    logger.info("Starting Hargineer.AI backend", extra={
        "service": "backend",
        "event": "startup"
    })
    
    # Note: Persona engine loading commented out for initial testing
    # Will be enabled once all dependencies are configured
    
    yield
    
    # Shutdown
    logger.info("Shutting down Hargineer.AI backend", extra={
        "service": "backend",
        "event": "shutdown"
    })
 
 
# Create FastAPI app
app = FastAPI(
    title="Hargineer.AI",
    description="Persona-centric healthcare document management system",
    version="0.1.0",
    lifespan=lifespan
)
 
# Configure CORS
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(doctor.router, prefix="/api/doctor", tags=["doctor"])
app.include_router(nurse.router, prefix="/api/nurse", tags=["nurse"])
app.include_router(lab_tech.router, prefix="/api/lab-tech", tags=["lab-tech"])
 
 
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Hargineer.AI Backend",
        "version": "0.1.0",
        "status": "operational"
    }
 
 
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_config=None  # Use our custom logging config
    )