
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.database import engine
from app.routes.employees import router as employee_router
from app.routes.brands import router as brand_router
from app.routes.processes import router as process_router
from app.routes.pods import router as pod_router
from app.routes.assignments import router as assignment_router
from app.routes.leaves import router as leave_router
from app.routes.availability import router as availability_router
from app.routes.operating_rules import router as operating_rule_router
from app.routes.holidays import router as holiday_router
from app.routes.coverage import router as coverage_router
from app.routes.roster import router as roster_router
from app.seed import seed_demo_data
from app.database import Base, SessionLocal
from app import models
# Create FastAPI application
API_PREFIX = "/api" if os.getenv("VERCEL") else ""
app = FastAPI(
    title="DataStraw Smart Roster Management",
    description="Employee Scheduling and Roster Management API",
    version="1.0.0",
    docs_url=f"{API_PREFIX}/docs",
    redoc_url=f"{API_PREFIX}/redoc",
    openapi_url=f"{API_PREFIX}/openapi.json",
)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(employee_router, prefix=API_PREFIX)
app.include_router(brand_router, prefix=API_PREFIX)
app.include_router(process_router, prefix=API_PREFIX)
app.include_router(pod_router, prefix=API_PREFIX)
app.include_router(assignment_router, prefix=API_PREFIX)
app.include_router(leave_router, prefix=API_PREFIX)
app.include_router(availability_router, prefix=API_PREFIX)
app.include_router(operating_rule_router, prefix=API_PREFIX)
app.include_router(holiday_router, prefix=API_PREFIX)
app.include_router(coverage_router, prefix=API_PREFIX)
app.include_router(roster_router, prefix=API_PREFIX)


@app.on_event("startup")
def initialize_application():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
# Homepage
@app.get(f"{API_PREFIX}/")
def home():
    return {
        "message": "DataStraw Smart Roster Management API is running!"
    }


# Health check
@app.get(f"{API_PREFIX}/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DataStraw Roster Management"
    }


# Database connection check
@app.get(f"{API_PREFIX}/database-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "Database connected successfully!"
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
