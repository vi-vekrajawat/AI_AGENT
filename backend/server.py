from fastapi import FastAPI
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager

from models.database import db
from routes.auth_routes import router as auth_router
from routes.agent_routes import router as agent_router

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    mongo_url = os.environ['MONGO_URL']
    db_name = os.environ['DB_NAME']
    await db.connect(mongo_url, db_name)
    logger.info(f"AI OS Backend started - Database: {db_name}")
    yield
    # Shutdown
    await db.close()
    logger.info("AI OS Backend shutdown")

# Create the main app
app = FastAPI(
    title="Personal AI Operating System",
    description="AI agent that executes real-world actions",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(agent_router)

@app.get("/api/")
async def root():
    return {
        "message": "Personal AI Operating System API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected"
    }