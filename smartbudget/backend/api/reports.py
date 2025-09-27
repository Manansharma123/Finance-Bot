from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
import csv
from io import StringIO
from database import get_db
from models.expense import Expense
from models.budget import Budget

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.get("/monthly-summary")
async def get_monthly_summary(
    year: int = datetime.now().year,
    month: int = datetime.now().month,
    db: Session = Depends(get_db)
):
    """Get monthly expense summary"""
    # Get expenses for the specified month
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    expenses = db.query(Expense).filter(
        Expense.date >= start_date,
        Expense.date < end_date
    ).all()
    
    # Get budgets for the specified month
    budgets = db.query(Budget).filter(
        Budget.year == year,
        Budget.month == month
    ).all()
    
    # Calculate summary statistics
    total_spent = sum(expense.amount for expense in expenses)
    category_breakdown = {}
    
    for expense in expenses:
        category = expense.category.value.lower()
        if category not in category_breakdown:
            category_breakdown[category] = 0
        category_breakdown[category] += expense.amount
    
    # Budget comparison
    budget_summary = {}
    for budget in budgets:
        category = budget.category.value.lower()
        budget_summary[category] = {
            "budgeted": budget.amount,
            "spent": category_breakdown.get(category, 0),
            "remaining": budget.amount - category_breakdown.get(category, 0)
        }
    
    return {
        "period": f"{year}-{month:02d}",
        "total_spent": total_spent,
        "category_breakdown": category_breakdown,
        "budget_summary": budget_summary,
        "expense_count": len(expenses)
    }

@router.get("/export/csv")
async def export_expenses_csv(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Export expenses as CSV"""
    # Parse date filters
    if start_date:
        start_date_obj = datetime.fromisoformat(start_date)
    else:
        # Default to 30 days ago
        start_date_obj = datetime.now() - timedelta(days=30)
    
    if end_date:
        end_date_obj = datetime.fromisoformat(end_date)
    else:
        end_date_obj = datetime.now()
    
    # Get expenses within date range
    expenses = db.query(Expense).filter(
        Expense.date >= start_date_obj,
        Expense.date <= end_date_obj
    ).all()
    
    # Create CSV content
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(["Date", "Category", "Description", "Amount"])
    
    # Write expense data
    for expense in expenses:
        writer.writerow([
            expense.date.isoformat(),
            expense.category.value,
            expense.description,
            expense.amount
        ])
    
    # Prepare response
    csv_content = output.getvalue()
    output.close()
    
    headers = {
        "Content-Disposition": f"attachment; filename=expenses_{start_date_obj.date()}_{end_date_obj.date()}.csv",
        "Content-Type": "text/csv"
    }
    
    return Response(content=csv_content, headers=headers)

@router.get("/category-analysis")
async def get_category_analysis(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Analyze spending by category over time"""
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Get expenses within date range
    expenses = db.query(Expense).filter(
        Expense.date >= start_date,
        Expense.date <= end_date
    ).all()
    
    # Group by category and calculate statistics
    category_stats = {}
    
    for expense in expenses:
        category = expense.category.value.lower()
        if category not in category_stats:
            category_stats[category] = {
                "total": 0,
                "count": 0,
                "average": 0,
                "max": 0,
                "min": float('inf')
            }
        
        stats = category_stats[category]
        stats["total"] += expense.amount
        stats["count"] += 1
        stats["max"] = max(stats["max"], expense.amount)
        stats["min"] = min(stats["min"], expense.amount)
    
    # Calculate averages
    for category, stats in category_stats.items():
        if stats["count"] > 0:
            stats["average"] = stats["total"] / stats["count"]
        # Handle case where min was never updated
        if stats["min"] == float('inf'):
            stats["min"] = 0
    
    return {
        "period_days": days,
        "category_statistics": category_stats,
        "total_expenses": len(expenses),
        "total_spent": sum(expense.amount for expense in expenses)
    }

@router.get("/budget-performance")
async def get_budget_performance(
    year: int = datetime.now().year,
    month: int = datetime.now().month,
    db: Session = Depends(get_db)
):
    """Analyze budget performance"""
    # Get budgets for the specified month
    budgets = db.query(Budget).filter(
        Budget.year == year,
        Budget.month == month
    ).all()
    
    # Get expenses for the specified month
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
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
    
    # Analyze budget performance
    performance = []
    for budget in budgets:
        category = budget.category.value.lower()
        budgeted = budget.amount
        spent = category_spending.get(category, 0)
        remaining = budgeted - spent
        percentage_used = (spent / budgeted * 100) if budgeted > 0 else 0
        
        performance.append({
            "category": category,
            "budgeted": budgeted,
            "spent": spent,
            "remaining": remaining,
            "percentage_used": percentage_used,
            "status": _get_budget_status(percentage_used)
        })
    
    return {
        "period": f"{year}-{month:02d}",
        "budget_performance": performance
    }

def _get_budget_status(percentage_used: float) -> str:
    """Get budget status based on percentage used"""
    if percentage_used > 100:
        return "exceeded"
    elif percentage_used >= 90:
        return "critical"
    elif percentage_used >= 75:
        return "warning"
    else:
        return "good"