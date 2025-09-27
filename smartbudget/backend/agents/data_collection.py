from typing import Dict, Any
from agents.base import BaseAgent
from models.expense import ExpenseCategory
from ai.service import AIService
import re

class DataCollectionAgent(BaseAgent):
    """Agent responsible for validating input and AI categorization of expenses"""
    
    def __init__(self):
        super().__init__("DataCollectionAgent")
        self.ai_service = AIService()
    
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate expense data and perform AI categorization"""
        # Validate required fields
        if "amount" not in data or not isinstance(data["amount"], (int, float)):
            raise ValueError("Invalid amount")
        
        if "description" not in data or not isinstance(data["description"], str):
            raise ValueError("Invalid description")
        
        # AI categorization based on description
        category = self.ai_service.categorize_expense(data["description"])
        
        # Convert string category to ExpenseCategory enum
        try:
            category_enum = ExpenseCategory(category)
        except ValueError:
            category_enum = ExpenseCategory.OTHER
        
        return {
            "amount": float(data["amount"]),
            "category": category_enum,
            "description": data["description"],
            "date": data.get("date")
        }
    
    def _categorize_expense_rule_based(self, description: str) -> ExpenseCategory:
        """Rule-based categorization as fallback"""
        description = description.lower()
        
        # Food-related keywords
        food_keywords = ["food", "restaurant", "meal", "grocery", "groceries", "dining", "lunch", "dinner", "breakfast", "coffee", "cafe"]
        if any(keyword in description for keyword in food_keywords):
            return ExpenseCategory.FOOD
        
        # Transportation-related keywords
        transport_keywords = ["gas", "fuel", "car", "transport", "uber", "taxi", "bus", "train", "flight", "parking", "toll"]
        if any(keyword in description for keyword in transport_keywords):
            return ExpenseCategory.TRANSPORTATION
        
        # Entertainment-related keywords
        entertainment_keywords = ["movie", "concert", "entertainment", "fun", "game", "ticket", "show", "theater"]
        if any(keyword in description for keyword in entertainment_keywords):
            return ExpenseCategory.ENTERTAINMENT
        
        # Utilities-related keywords
        utilities_keywords = ["electricity", "water", "gas", "internet", "phone", "utility", "bill"]
        if any(keyword in description for keyword in utilities_keywords):
            return ExpenseCategory.UTILITIES
        
        # Healthcare-related keywords
        healthcare_keywords = ["doctor", "hospital", "medicine", "pharmacy", "health", "medical", "dentist"]
        if any(keyword in description for keyword in healthcare_keywords):
            return ExpenseCategory.HEALTHCARE
        
        # Shopping-related keywords
        shopping_keywords = ["clothing", "shop", "store", "purchase", "buy", "mall", "retail"]
        if any(keyword in description for keyword in shopping_keywords):
            return ExpenseCategory.SHOPPING
        
        # Default to other
        return ExpenseCategory.OTHER