from typing import Dict, Any, List
from agents.base import BaseAgent
from models.expense import ExpenseCategory
from datetime import datetime, timedelta
from collections import defaultdict

class AnalysisAgent(BaseAgent):
    """Agent responsible for calculating spending patterns and daily rates"""
    
    def __init__(self):
        super().__init__("AnalysisAgent")
    
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate spending patterns and daily rates"""
        expenses = data.get("expenses", [])
        budgets = data.get("budgets", [])
        
        # Calculate total spending by category
        category_spending = self._calculate_category_spending(expenses)
        
        # Calculate daily spending rate
        daily_rate = self._calculate_daily_rate(expenses)
        
        # Calculate monthly spending projection
        monthly_projection = self._calculate_monthly_projection(daily_rate)
        
        # Compare with budgets
        budget_comparison = self._compare_with_budgets(category_spending, budgets)
        
        return {
            "category_spending": category_spending,
            "daily_rate": daily_rate,
            "monthly_projection": monthly_projection,
            "budget_comparison": budget_comparison
        }
    
    def _calculate_category_spending(self, expenses: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate total spending by category"""
        category_spending = defaultdict(float)
        for expense in expenses:
            category = expense["category"]
            amount = expense["amount"]
            category_spending[category] += amount
        return dict(category_spending)
    
    def _calculate_daily_rate(self, expenses: List[Dict[str, Any]]) -> float:
        """Calculate average daily spending rate"""
        if not expenses:
            return 0.0
        
        # Sort expenses by date
        sorted_expenses = sorted(expenses, key=lambda x: x.get("date", datetime.now()))
        
        # Calculate date range
        first_date = sorted_expenses[0].get("date", datetime.now())
        last_date = sorted_expenses[-1].get("date", datetime.now())
        
        # If all expenses are on the same day, use 1 day as range
        date_diff = (last_date - first_date).days or 1
        
        # Calculate total spending
        total_spending = sum(expense["amount"] for expense in expenses)
        
        # Calculate daily rate
        return total_spending / date_diff if date_diff > 0 else total_spending
    
    def _calculate_monthly_projection(self, daily_rate: float) -> float:
        """Calculate projected monthly spending based on daily rate"""
        # Get days in current month
        now = datetime.now()
        days_in_month = (now.replace(month=now.month % 12 + 1, day=1) - timedelta(days=1)).day
        return daily_rate * days_in_month
    
    def _compare_with_budgets(self, category_spending: Dict[str, float], budgets: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """Compare spending with budgets"""
        comparison = {}
        
        # Create budget lookup by category
        budget_lookup = {budget["category"]: budget["amount"] for budget in budgets}
        
        for category, spent in category_spending.items():
            budget_amount = budget_lookup.get(category, 0)
            remaining = budget_amount - spent
            percentage_used = (spent / budget_amount * 100) if budget_amount > 0 else 0
            
            comparison[category] = {
                "spent": spent,
                "budget": budget_amount,
                "remaining": remaining,
                "percentage_used": percentage_used
            }
        
        return comparison