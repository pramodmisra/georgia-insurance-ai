"""
Georgia Insurance AI — FastAPI Backend
Entry point for the lead gen platform
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from api.routes import chat, leads, coverage, documents
from api.middleware import setup_middleware
from models.lead import Base
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./insurance.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create DB tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")
    print("✅ Georgia Insurance AI backend ready")
    yield
    # Shutdown cleanup here if needed


app = FastAPI(
    title="Georgia Insurance AI API",
    description="Lead generation platform for personal lines insurance in Georgia",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "http://localhost:5173"),
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_middleware(app)

# Register routes
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(leads.router, prefix="/api/leads", tags=["Leads"])
app.include_router(coverage.router, prefix="/api/coverage", tags=["Coverage"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "georgia-insurance-ai"}
