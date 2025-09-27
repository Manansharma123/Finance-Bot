from typing import Dict, Any, List
from agents.base import BaseAgent
from datetime import datetime
from ai.service import AIService

class AlertAgent(BaseAgent):
    """Agent responsible for generating proactive warnings and recommendations"""
    
    def __init__(self):
        super().__init__("AlertAgent")
        self.ai_service = AIService()
    
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate alerts and recommendations based on predictions"""
        predictions = data.get("predictions", [])
        analysis_results = data.get("analysis_results", {})
        total_budget = data.get("total_budget", 0)
        total_spent = data.get("total_spent", 0)
        
        # Use AI service for generating alerts and recommendations
        ai_results = self.ai_service.generate_alerts_and_recommendations({
            "predictions": predictions,
            "analysis_results": analysis_results,
            "total_budget": total_budget,
            "total_spent": total_spent
        })
        
        alerts = ai_results.get("alerts", [])
        recommendations = ai_results.get("recommendations", [])
        
        # Generate alerts from predictions (rule-based as fallback)
        for prediction in predictions:
            if prediction["overrun_date"]:
                alerts.append({
                    "type": "budget_overrun_warning",
                    "category": prediction["category"],
                    "message": prediction["message"],
                    "severity": "high"
                })
            else:
                # Check if spending is approaching budget (over 80%)
                category = prediction["category"]
                budget_comparison = analysis_results.get("budget_comparison", {}).get(category, {})
                percentage_used = budget_comparison.get("percentage_used", 0)
                
                if percentage_used >= 80:
                    alerts.append({
                        "type": "budget_approaching_limit",
                        "category": category,
                        "message": f"{category} budget is {percentage_used:.1f}% used. Consider reducing spending.",
                        "severity": "medium"
                    })
        
        # Generate overall budget recommendations (rule-based as fallback)
        if total_budget > 0:
            overall_percentage = (total_spent / total_budget) * 100
            
            if overall_percentage >= 90:
                recommendations.append({
                    "type": "overall_budget_critical",
                    "message": f"Critical: You've used {overall_percentage:.1f}% of your total budget. Immediate action required.",
                    "priority": "high"
                })
            elif overall_percentage >= 75:
                recommendations.append({
                    "type": "overall_budget_warning",
                    "message": f"Warning: You've used {overall_percentage:.1f}% of your total budget. Consider reviewing your expenses.",
                    "priority": "medium"
                })
            
            # Suggest categories to reduce spending
            budget_comparison = analysis_results.get("budget_comparison", {})
            for category, comparison in budget_comparison.items():
                percentage_used = comparison.get("percentage_used", 0)
                if percentage_used >= 70:
                    recommendations.append({
                        "type": "reduce_spending",
                        "category": category,
                        "message": f"Consider reducing {category} spending. You've used {percentage_used:.1f}% of your budget for this category.",
                        "priority": "medium"
                    })
        
        # Add general recommendations
        daily_rate = analysis_results.get("daily_rate", 0)
        if daily_rate > 0:
            recommendations.append({
                "type": "spending_awareness",
                "message": f"Your average daily spending is ${daily_rate:.2f}. Track your expenses regularly to stay within budget.",
                "priority": "low"
            })
        
        # Remove duplicate alerts and recommendations
        alerts = self._remove_duplicates(alerts)
        recommendations = self._remove_duplicates(recommendations)
        
        return {
            "alerts": alerts,
            "recommendations": recommendations
        }
    
    def _remove_duplicates(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate items from a list based on their message content"""
        seen_messages = set()
        unique_items = []
        
        for item in items:
            message = item.get("message", "")
            if message not in seen_messages:
                seen_messages.add(message)
                unique_items.append(item)
        
        return unique_items