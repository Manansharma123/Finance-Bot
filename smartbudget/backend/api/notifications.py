from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from database import get_db
from models.expense import Expense
from models.budget import Budget
from models.user import User
from utils.email_service import EmailService

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

@router.get("/upcoming-budgets")
async def get_upcoming_budget_warnings(user_email: Optional[str] = None, db: Session = Depends(get_db)):
    """Get warnings for budgets that are close to being exceeded"""
    # Get current month budgets
    now = datetime.now()
    budgets = db.query(Budget).filter(
        Budget.year == now.year,
        Budget.month == now.month
    ).all()
    
    # Get current month expenses
    start_date = datetime(now.year, now.month, 1)
    if now.month == 12:
        end_date = datetime(now.year + 1, 1, 1)
    else:
        end_date = datetime(now.year, now.month + 1, 1)
    
    expenses = db.query(Expense).filter(
        Expense.date >= start_date,
        Expense.date < end_date
    ).all()
    
    # Calculate spending by category
    category_spending = {}
    for expense in expenses:
        category = expense.category.value.lower()
        if category not in category_spending:
            category_spending[category] = 0
        category_spending[category] += expense.amount
    
    # Generate warnings for budgets that are 75% or more used
    warnings = []
    for budget in budgets:
        category = budget.category.value.lower()
        budgeted = budget.amount
        spent = category_spending.get(category, 0)
        remaining = budgeted - spent
        percentage_used = (spent / budgeted * 100) if budgeted > 0 else 0
        
        if percentage_used >= 75:
            warning = {
                "category": category,
                "budgeted": budgeted,
                "spent": spent,
                "remaining": remaining,
                "percentage_used": percentage_used,
                "warning_level": _get_warning_level(percentage_used),
                "message": f"{category.capitalize()} budget is {percentage_used:.1f}% used (${remaining:.2f} remaining)"
            }
            warnings.append(warning)
            
            # Send email alert if user_email is provided
            if user_email:
                email_service = EmailService()
                email_service.send_budget_alert(
                    user_email, category, budgeted, spent, remaining, percentage_used
                )
    
    return warnings

@router.get("/recent-expenses")
async def get_recent_expenses(limit: int = 5, db: Session = Depends(get_db)):
    """Get recent expenses"""
    expenses = db.query(Expense).order_by(Expense.date.desc()).limit(limit).all()
    
    return [
        {
            "id": expense.id,
            "amount": expense.amount,
            "category": expense.category.value.lower(),
            "description": expense.description,
            "date": expense.date.isoformat()
        }
        for expense in expenses
    ]

@router.get("/monthly-summary")
async def get_quick_monthly_summary(user_email: Optional[str] = None, db: Session = Depends(get_db)):
    """Get a quick monthly summary"""
    now = datetime.now()
    
    # Get current month expenses
    start_date = datetime(now.year, now.month, 1)
    if now.month == 12:
        end_date = datetime(now.year + 1, 1, 1)
    else:
        end_date = datetime(now.year, now.month + 1, 1)
    
    expenses = db.query(Expense).filter(
        Expense.date >= start_date,
        Expense.date < end_date
    ).all()
    
    # Get current month budgets
    budgets = db.query(Budget).filter(
        Budget.year == now.year,
        Budget.month == now.month
    ).all()
    
    # Calculate totals
    total_spent = sum(expense.amount for expense in expenses)
    total_budgeted = sum(budget.amount for budget in budgets)
    remaining_budget = total_budgeted - total_spent
    percentage_used = (total_spent / total_budgeted * 100) if total_budgeted > 0 else 0
    
    summary = {
        "total_spent": total_spent,
        "total_budgeted": total_budgeted,
        "remaining_budget": remaining_budget,
        "percentage_used": percentage_used,
        "expense_count": len(expenses)
    }
    
    # Send email summary if user_email is provided
    if user_email:
        email_service = EmailService()
        email_service.send_monthly_summary(
            user_email, total_spent, total_budgeted, remaining_budget, percentage_used, len(expenses)
        )
    
    return summary

def _get_warning_level(percentage_used: float) -> str:
    """Get warning level based on percentage used"""
    if percentage_used >= 90:
        return "critical"
    elif percentage_used >= 75:
        return "warning"
    else:
        return "info"