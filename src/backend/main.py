
from src.backend.routes import vehicles, gate, vision, yard ,shipments
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from src.backend.database import Base, engine, get_db
from src.backend import models
from fastapi.middleware.cors import CORSMiddleware


# ==========================================
# 1. INITIALIZE FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="SmartGate API",
    description="""
    SmartGate - Intelligent Truck Gate Management System.

    This backend manages:
    - Vehicle registration
    - Driver information
    - Shipment management
    - Automated gate entry and exit
    - Yard inventory and parking management
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(vehicles.router)
app.include_router(gate.router)
app.include_router(vision.router)
app.include_router(yard.router)
app.include_router(shipments.router)


# ==========================================
# 2. ROOT ENDPOINT
# ==========================================

@app.get("/", tags=["General"])
def home():

    return {
        "message": "Welcome to SmartGate API",
        "project": "SmartGate",
        "version": "1.0.0",
        "status": "Running"
    }


# ==========================================
# 3. HEALTH CHECK ENDPOINT
# ==========================================

@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):

    try:
        # Test database connectivity
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "application": "SmartGate API",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )
