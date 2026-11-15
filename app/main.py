from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.db.database import create_db_and_tables
from app.models import *
from app.api.routes.mission import router as mission_router
from app.api.routes.building import router as building_router
from app.api.routes.event import router as event_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.greenhouse import router as greenhouse_router
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables when the application starts
    create_db_and_tables()
    yield


app = FastAPI(
    title="ORBITIQUE API",
    description="Junior Astronaut Mission Trainer",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Confiuration

# CORS Configuration
frontend_url = os.getenv("FRONTEND_URL", "")

allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(mission_router)
app.include_router(building_router)
app.include_router(event_router)
app.include_router(dashboard_router)
app.include_router(greenhouse_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to ORBITIQUE Mission Control",
        "status": "online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }