from typing import Dict, Any
from agents.data_collection import DataCollectionAgent
from agents.analysis import AnalysisAgent
from agents.prediction import PredictionAgent
from agents.alert import AlertAgent
from sqlalchemy.orm import Session
from models.expense import Expense
from models.budget import Budget

class SmartBudgetWorkflow:
    """LangGraph-like workflow orchestrating the multi-agent system"""
    
    def __init__(self):
        self.data_collection_agent = DataCollectionAgent()
        self.analysis_agent = AnalysisAgent()
        self.prediction_agent = PredictionAgent()
        self.alert_agent = AlertAgent()
    
    async def process_expense(self, expense_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Process a new expense through the multi-agent system"""
        # Step 1: Data collection and validation
        validated_data = await self.data_collection_agent.process(expense_data)
        
        # Save the expense to database
        db_expense = Expense(**validated_data)
        db.add(db_expense)
        db.commit()
        db.refresh(db_expense)
        
        # Step 2: Analysis of spending patterns
        # Get all expenses and budgets from database
        expenses = db.query(Expense).all()
        budgets = db.query(Budget).all()
        
        # Convert to dictionaries for processing
        expense_dicts = [
            {
                "amount": e.amount,
                "category": e.category.value,
                "description": e.description,
                "date": e.date
            }
            for e in expenses
        ]
        
        budget_dicts = [
            {
                "category": b.category.value,
                "amount": b.amount
            }
            for b in budgets
        ]
        
        analysis_input = {
            "expenses": expense_dicts,
            "budgets": budget_dicts
        }
        
        analysis_results = await self.analysis_agent.process(analysis_input)
        
        # Step 3: Prediction of budget overruns
        prediction_input = {
            "analysis_results": analysis_results,
            "budgets": budget_dicts
        }
        
        prediction_results = await self.prediction_agent.process(prediction_input)
        
        # Step 4: Generate alerts and recommendations
        alert_input = {
            "predictions": prediction_results.get("predictions", []),
            "analysis_results": analysis_results,
            "total_budget": prediction_results.get("total_budget", 0),
            "total_spent": prediction_results.get("total_spent", 0)
        }
        
        alert_results = await self.alert_agent.process(alert_input)
        
        # Combine all results
        return {
            "expense": {
                "id": db_expense.id,
                "amount": db_expense.amount,
                "category": db_expense.category.value,
                "description": db_expense.description,
                "date": db_expense.date.isoformat() if db_expense.date else None
            },
            "analysis": analysis_results,
            "predictions": prediction_results,
            "alerts": alert_results
        }
    
    async def get_dashboard_data(self, db: Session) -> Dict[str, Any]:
        """Get all data needed for the dashboard"""
        # Get all expenses and budgets from database
        expenses = db.query(Expense).all()
        budgets = db.query(Budget).all()
        
        # Convert to dictionaries for processing
        expense_dicts = [
            {
                "amount": e.amount,
                "category": e.category.value,
                "description": e.description,
                "date": e.date
            }
            for e in expenses
        ]
        
        budget_dicts = [
            {
                "category": b.category.value,
                "amount": b.amount
            }
            for b in budgets
        ]
        
        # Perform analysis
        analysis_input = {
            "expenses": expense_dicts,
            "budgets": budget_dicts
        }
        
        analysis_results = await self.analysis_agent.process(analysis_input)
        
        # Perform prediction
        prediction_input = {
            "analysis_results": analysis_results,
            "budgets": budget_dicts
        }
        
        prediction_results = await self.prediction_agent.process(prediction_input)
        
        # Generate alerts
        alert_input = {
            "predictions": prediction_results.get("predictions", []),
            "analysis_results": analysis_results,
            "total_budget": prediction_results.get("total_budget", 0),
            "total_spent": prediction_results.get("total_spent", 0)
        }
        
        alert_results = await self.alert_agent.process(alert_input)
        
        return {
            "expenses": expense_dicts,
            "budgets": budget_dicts,
            "analysis": analysis_results,
            "predictions": prediction_results,
            "alerts": alert_results
        }