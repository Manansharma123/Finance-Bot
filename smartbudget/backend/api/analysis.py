from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
from database import get_db
from agents.workflow import SmartBudgetWorkflow

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

@router.get("/dashboard")
async def get_dashboard_data(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get all data needed for the dashboard including AI-powered predictions and alerts"""
    workflow = SmartBudgetWorkflow()
    dashboard_data = await workflow.get_dashboard_data(db)
    return dashboard_data