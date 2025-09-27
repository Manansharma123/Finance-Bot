from fastapi import APIRouter, Depends
from typing import Dict, Any, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import get_db
from models.expense import Expense
from models.budget import Budget
from ai.service import AIService

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/insights")
async def get_advanced_insights(db: Session = Depends(get_db)):
    """Get advanced financial insights"""
    # Get all expenses
    expenses = db.query(Expense).all()
    expense_data = [
        {
            "amount": expense.amount,
            "category": expense.category.value.lower(),
            "description": expense.description,
            "date": expense.date.isoformat()
        }
        for expense in expenses
    ]
    
    # Get all budgets
    budgets = db.query(Budget).all()
    budget_data = [
        {
            "category": budget.category.value.lower(),
            "amount": budget.amount
        }
        for budget in budgets
    ]
    
    # Use AI service for advanced insights
    ai_service = AIService()
    insights = ai_service.generate_financial_insights(expense_data)
    
    # Add budget data to insights
    insights["budgets"] = budget_data
    
    return insights

@router.get("/trends")
async def get_spending_trends(db: Session = Depends(get_db)):
    """Get spending trends over time"""
    # Get expenses from the last 6 months
    six_months_ago = datetime.now() - timedelta(days=180)
    expenses = db.query(Expense).filter(Expense.date >= six_months_ago).all()
    
    # Group expenses by month
    monthly_spending = {}
    category_spending = {}
    
    for expense in expenses:
        month_key = expense.date.strftime("%Y-%m")
        if month_key not in monthly_spending:
            monthly_spending[month_key] = 0
        monthly_spending[month_key] += expense.amount
        
        category = expense.category.value.lower()
        if category not in category_spending:
            category_spending[category] = 0
        category_spending[category] += expense.amount
    
    return {
        "monthly_trends": monthly_spending,
        "category_breakdown": category_spending
    }

@router.get("/predictions/advanced")
async def get_advanced_predictions(db: Session = Depends(get_db)):
    """Get advanced budget predictions"""
    # This would implement more sophisticated prediction algorithms
    # For now, we'll return a placeholder
    return {
        "message": "Advanced predictions will be implemented in future versions",
        "features": [
            "Machine learning-based spending pattern recognition",
            "Seasonal trend analysis",
            "Peer group comparison",
            "Economic indicator integration"
        ]
    }