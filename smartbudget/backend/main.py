import os
from dotenv import load_dotenv

# Load environment variables from the same directory as this file
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.expenses import router as expenses_router
from api.budgets import router as budgets_router
from api.analysis import router as analysis_router
from api.analytics import router as analytics_router
from api.reports import router as reports_router
from api.notifications import router as notifications_router
from api.users import router as users_router
from database import init_db

# Initialize the database
init_db()

app = FastAPI(title="SmartBudget API", description="AI-powered expense tracking application")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers without prefixes since they're already defined in the routers
app.include_router(expenses_router)
app.include_router(budgets_router)
app.include_router(analysis_router)
app.include_router(analytics_router)
app.include_router(reports_router)
app.include_router(notifications_router)
app.include_router(users_router)

@app.get("/")
async def root():
    return {"message": "Welcome to SmartBudget API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}