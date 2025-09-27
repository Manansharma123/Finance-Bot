import os
import json
from typing import Dict, Any, List
from openai import OpenAI

class AIService:
    """AI Service for interacting with DeepSeek R1 0528 Qwen3 8B model"""
    
    def __init__(self):
        # Initialize the DeepSeek client
        # Note: DeepSeek API is compatible with OpenAI API format
        api_key = os.getenv("DEEPSEEK_API_KEY", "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")
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v1"
        )
        self.ai_available = True
    
    def categorize_expense(self, description: str) -> str:
        """AI-based categorization of expenses based on description"""
        if not self.ai_available:
            return self._categorize_expense_rule_based(description)
            
        prompt = f"""
        You are an AI assistant that categorizes expenses based on their descriptions.
        Please categorize the following expense description into one of these categories:
        - food
        - transportation
        - entertainment
        - utilities
        - healthcare
        - shopping
        - other
        
        Expense description: "{description}"
        
        Respond with only the category name in lowercase.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that categorizes expenses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            category = response.choices[0].message.content.strip().lower()
            
            # Validate the category
            valid_categories = ["food", "transportation", "entertainment", "utilities", "healthcare", "shopping", "other"]
            if category in valid_categories:
                return category
            else:
                return "other"
        except Exception as e:
            print(f"Error categorizing expense: {e}")
            # Fallback to rule-based categorization
            self.ai_available = False
            return self._categorize_expense_rule_based(description)
    
    def _categorize_expense_rule_based(self, description: str) -> str:
        """Rule-based categorization as fallback"""
        description = description.lower()
        
        # Food-related keywords
        food_keywords = ["food", "restaurant", "meal", "grocery", "groceries", "dining", "lunch", "dinner", "breakfast", "coffee", "cafe", "pizza"]
        if any(keyword in description for keyword in food_keywords):
            return "food"
        
        # Transportation-related keywords
        transport_keywords = ["gas", "fuel", "car", "transport", "uber", "taxi", "bus", "train", "flight", "parking", "toll"]
        if any(keyword in description for keyword in transport_keywords):
            return "transportation"
        
        # Entertainment-related keywords
        entertainment_keywords = ["movie", "concert", "entertainment", "fun", "game", "ticket", "show", "theater"]
        if any(keyword in description for keyword in entertainment_keywords):
            return "entertainment"
        
        # Utilities-related keywords
        utilities_keywords = ["electricity", "water", "gas", "internet", "phone", "utility", "bill"]
        if any(keyword in description for keyword in utilities_keywords):
            return "utilities"
        
        # Healthcare-related keywords
        healthcare_keywords = ["doctor", "hospital", "medicine", "pharmacy", "health", "medical", "dentist"]
        if any(keyword in description for keyword in healthcare_keywords):
            return "healthcare"
        
        # Shopping-related keywords
        shopping_keywords = ["clothing", "shop", "store", "purchase", "buy", "mall", "retail"]
        if any(keyword in description for keyword in shopping_keywords):
            return "shopping"
        
        # Default to other
        return "other"
    
    def generate_budget_prediction(self, category: str, spent: float, budget: float, daily_rate: float, days_remaining: int) -> Dict[str, Any]:
        """Generate budget predictions using AI"""
        if not self.ai_available:
            return self._generate_budget_prediction_rule_based(category, spent, budget, daily_rate, days_remaining)
            
        prompt = f"""
        You are an AI financial advisor. Based on the following information, predict if the user will exceed their budget:
        
        Category: {category}
        Amount spent so far: ${spent:.2f}
        Budget limit: ${budget:.2f}
        Daily spending rate: ${daily_rate:.2f}
        Days remaining in month: {days_remaining}
        
        Please provide:
        1. A prediction of whether the budget will be exceeded
        2. If exceeded, the expected date of overrun
        3. If not exceeded, a reassuring message
        4. A recommendation to stay within budget if needed
        
        Respond in JSON format with the following structure:
        {{
            "overrun_date": "YYYY-MM-DD or null",
            "overrun_amount": 0.0,
            "message": "string",
            "recommendation": "string"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a helpful financial advisor that predicts budget overruns. Always respond in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            # Parse the JSON response from AI
            try:
                content = response.choices[0].message.content.strip()
                # Remove any markdown code block markers if present
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                
                result = json.loads(content)
                
                # Validate required fields
                required_fields = ["overrun_date", "overrun_amount", "message", "recommendation"]
                for field in required_fields:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")
                
                return result
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Error parsing AI response: {e}")
                # Fallback to rule-based prediction
                self.ai_available = False
                return self._generate_budget_prediction_rule_based(category, spent, budget, daily_rate, days_remaining)
        except Exception as e:
            print(f"Error generating budget prediction: {e}")
            # Fallback to rule-based prediction
            self.ai_available = False
            return self._generate_budget_prediction_rule_based(category, spent, budget, daily_rate, days_remaining)
    
    def _generate_budget_prediction_rule_based(self, category: str, spent: float, budget: float, daily_rate: float, days_remaining: int) -> Dict[str, Any]:
        """Rule-based budget prediction as fallback"""
        # If no budget is set, we can't make predictions
        if budget <= 0:
            return {
                "overrun_date": None,
                "overrun_amount": 0.0,
                "message": f"No budget set for {category} category.",
                "recommendation": f"Consider setting a budget for {category} to track your spending."
            }
        
        # Calculate remaining budget
        remaining_budget = budget - spent
        
        # If already over budget
        if remaining_budget < 0:
            return {
                "overrun_date": "today",
                "overrun_amount": abs(remaining_budget),
                "message": f"Budget already exceeded for {category} by ${abs(remaining_budget):.2f}",
                "recommendation": f"Immediate action needed: Reduce {category} spending to get back on track."
            }
        
        # If daily rate is zero or negative, no spending is happening
        if daily_rate <= 0:
            return {
                "overrun_date": None,
                "overrun_amount": 0.0,
                "message": f"At current spending rate, {category} budget will not be exceeded this month.",
                "recommendation": f"Your {category} spending is well within budget. Keep up the good work!"
            }
        
        # Calculate days until budget is exceeded
        days_until_overrun = remaining_budget / daily_rate
        
        # If budget will be exceeded this month
        if days_until_overrun <= days_remaining:
            # Calculate overrun date (simplified)
            overrun_amount = (days_until_overrun * daily_rate) - remaining_budget
            return {
                "overrun_date": "within_month",
                "overrun_amount": overrun_amount,
                "message": f"At current spending rate, {category} budget will be exceeded by ${overrun_amount:.2f} within the month.",
                "recommendation": f"Consider reducing {category} spending by ${daily_rate:.2f} per day to stay within budget."
            }
        else:
            # Budget will not be exceeded
            projected_spending = spent + (daily_rate * days_remaining)
            return {
                "overrun_date": None,
                "overrun_amount": 0.0,
                "message": f"At current spending rate, {category} budget will not be exceeded this month. Projected spending: ${projected_spending:.2f} of ${budget:.2f}",
                "recommendation": f"Your {category} spending is on track. Continue monitoring to stay within budget."
            }
    
    def generate_alerts_and_recommendations(self, spending_data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """Generate personalized alerts and recommendations using AI"""
        if not self.ai_available:
            return self._generate_alerts_and_recommendations_rule_based(spending_data)
            
        prompt = f"""
        You are an AI financial advisor. Based on the following spending data, generate personalized alerts and recommendations:
        
        Spending data: {spending_data}
        
        Please provide:
        1. Critical alerts for budgets that are exceeded or close to being exceeded
        2. General recommendations for better budget management
        3. Overall financial health assessment
        
        Respond in JSON format with the following structure:
        {{
            "alerts": [
                {{
                    "type": "string",
                    "category": "string",
                    "message": "string",
                    "severity": "high|medium|low"
                }}
            ],
            "recommendations": [
                {{
                    "type": "string",
                    "category": "string",
                    "message": "string",
                    "priority": "high|medium|low"
                }}
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a helpful financial advisor that provides budget alerts and recommendations. Always respond in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            # Parse the JSON response from AI
            try:
                content = response.choices[0].message.content.strip()
                # Remove any markdown code block markers if present
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                
                result = json.loads(content)
                
                # Validate required fields
                required_fields = ["alerts", "recommendations"]
                for field in required_fields:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")
                
                return result
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Error parsing AI response: {e}")
                # Fallback to rule-based alerts and recommendations
                self.ai_available = False
                return self._generate_alerts_and_recommendations_rule_based(spending_data)
        except Exception as e:
            print(f"Error generating alerts and recommendations: {e}")
            # Fallback to rule-based alerts and recommendations
            self.ai_available = False
            return self._generate_alerts_and_recommendations_rule_based(spending_data)
    
    def _generate_alerts_and_recommendations_rule_based(self, spending_data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """Rule-based alerts and recommendations as fallback"""
        alerts = []
        recommendations = []
        
        # Extract data
        analysis_results = spending_data.get("analysis_results", {})
        budgets = spending_data.get("budgets", [])
        predictions = spending_data.get("predictions", [])
        total_budget = spending_data.get("total_budget", 0)
        total_spent = spending_data.get("total_spent", 0)
        
        # Generate alerts from predictions
        for prediction in predictions:
            if prediction.get("overrun_date"):
                alerts.append({
                    "type": "budget_overrun_warning",
                    "category": prediction.get("category", "unknown"),
                    "message": prediction.get("message", "Budget overrun detected"),
                    "severity": "high"
                })
            else:
                # Check if spending is approaching budget (over 80%)
                category = prediction.get("category", "unknown")
                budget_comparison = analysis_results.get("budget_comparison", {}).get(category, {})
                percentage_used = budget_comparison.get("percentage_used", 0)
                
                if percentage_used >= 80:
                    alerts.append({
                        "type": "budget_approaching_limit",
                        "category": category,
                        "message": f"{category} budget is {percentage_used:.1f}% used. Consider reducing spending.",
                        "severity": "medium"
                    })
        
        # Generate overall budget recommendations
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
        
        # Add default recommendation about AI service
        recommendations.append({
            "type": "ai_service_unavailable",
            "message": "AI-powered financial analysis is currently unavailable. Using rule-based analysis instead.",
            "priority": "low"
        })
        
        return {
            "alerts": alerts,
            "recommendations": recommendations
        }
    
    def generate_financial_insights(self, spending_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate advanced financial insights using AI"""
        if not self.ai_available:
            return self._generate_financial_insights_rule_based(spending_history)
            
        prompt = f"""
        You are an AI financial analyst. Based on the user's spending history, provide advanced financial insights.
        
        Spending history: {spending_history}
        
        Please provide:
        1. Spending trends analysis
        2. Comparison with previous months (if available)
        3. Identification of unusual spending patterns
        4. Suggestions for optimizing expenses
        5. Long-term financial health assessment
        
        Respond in JSON format with the following structure:
        {{
            "trends": "string",
            "comparison": "string",
            "unusual_patterns": "string",
            "optimization_suggestions": "string",
            "long_term_assessment": "string"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "You are a helpful financial analyst that provides advanced financial insights. Always respond in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=600
            )
            
            # Parse the JSON response from AI
            try:
                content = response.choices[0].message.content.strip()
                # Remove any markdown code block markers if present
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                
                result = json.loads(content)
                return result
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Error parsing AI financial insights: {e}")
                # Fallback to rule-based insights
                self.ai_available = False
                return self._generate_financial_insights_rule_based(spending_history)
        except Exception as e:
            print(f"Error generating financial insights: {e}")
            # Fallback to rule-based insights
            self.ai_available = False
            return self._generate_financial_insights_rule_based(spending_history)
    
    def _generate_financial_insights_rule_based(self, spending_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Rule-based financial insights as fallback"""
        # Basic analysis
        total_spent = sum(expense["amount"] for expense in spending_history)
        categories: Dict[str, float] = {}
        for expense in spending_history:
            category = expense["category"]
            if category not in categories:
                categories[category] = 0.0
            categories[category] += expense["amount"]
        
        # Find highest spending category
        highest_category = "unknown"
        if categories:
            highest_category = max(categories, key=lambda x: categories[x])
        
        return {
            "trends": f"Total spending of ${total_spent:.2f} across {len(categories)} categories. Highest spending in {highest_category}.",
            "comparison": "Not enough data for comparison with previous months.",
            "unusual_patterns": "No unusual patterns detected with current data.",
            "optimization_suggestions": f"Consider reviewing {highest_category} expenses for potential savings.",
            "long_term_assessment": "Maintain current spending habits to stay within budget."
        }