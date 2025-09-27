from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models.expense import ExpenseCategory

class ExpenseBase(BaseModel):
    amount: float
    category: ExpenseCategory
    description: Optional[str] = None
    date: Optional[datetime] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    amount: Optional[float] = None
    category: Optional[ExpenseCategory] = None
    description: Optional[str] = None
    date: Optional[datetime] = None

class ExpenseInDB(ExpenseBase):
    id: int
    
    class Config:
        from_attributes = True