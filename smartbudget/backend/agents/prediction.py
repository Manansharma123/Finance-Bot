from typing import Dict, Any, List
from agents.base import BaseAgent
from datetime import datetime, timedelta
import calendar
from ai.service import AIService

class PredictionAgent(BaseAgent):
    """Agent responsible for forecasting budget overruns with specific dates"""
    
    def __init__(self):
        super().__init__("PredictionAgent")
        self.ai_service = AIService()
    
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Forecast budget overruns and predict future spending"""
        analysis_results = data.get("analysis_results", {})
        budgets = data.get("budgets", [])
        
        # Use AI service for predictions
        ai_predictions = self.ai_service.generate_alerts_and_recommendations({
            "analysis_results": analysis_results,
            "budgets": budgets
        })
        
        predictions = []
        
        # Get current date information
        now = datetime.now()
        days_in_month = calendar.monthrange(now.year, now.month)[1]
        days_remaining = days_in_month - now.day
        
        # Calculate predictions for each category
        budget_comparison = analysis_results.get("budget_comparison", {})
        daily_rate = analysis_results.get("daily_rate", 0)
        
        for category, comparison in budget_comparison.items():
            spent = comparison["spent"]
            budget = comparison["budget"]
            remaining_budget = comparison["remaining"]
            
            # If already over budget, predict overrun date as today
            if remaining_budget < 0:
                predictions.append({
                    "category": category,
                    "overrun_date": now.strftime("%Y-%m-%d"),
                    "overrun_amount": abs(remaining_budget),
                    "message": f"Budget already exceeded for {category} by ${abs(remaining_budget):.2f}"
                })
                continue
            
            # If no budget set, skip prediction
            if budget <= 0:
                continue
            
            # Calculate when budget will be exceeded based on daily rate
            if daily_rate > 0:
                # Days until budget is exceeded at current rate
                days_until_overrun = remaining_budget / daily_rate if daily_rate > 0 else float('inf')
                
                if days_until_overrun <= days_remaining:
                    # Predicted overrun date
                    overrun_date = now + timedelta(days=days_until_overrun)
                    predictions.append({
                        "category": category,
                        "overrun_date": overrun_date.strftime("%Y-%m-%d"),
                        "overrun_amount": remaining_budget,
                        "message": f"At current spending rate, {category} budget will be exceeded by ${remaining_budget:.2f} on {overrun_date.strftime('%B %d')}"
                    })
                else:
                    # Will not exceed budget this month
                    predictions.append({
                        "category": category,
                        "overrun_date": None,
                        "overrun_amount": 0,
                        "message": f"At current spending rate, {category} budget will not be exceeded this month. Projected spending: ${spent + (daily_rate * days_remaining):.2f} of ${budget:.2f}"
                    })
        
        return {
            "predictions": predictions,
            "monthly_projection": analysis_results.get("monthly_projection", 0),
            "total_budget": sum(budget["amount"] for budget in budgets),
            "total_spent": sum(comparison["spent"] for comparison in budget_comparison.values())
        }