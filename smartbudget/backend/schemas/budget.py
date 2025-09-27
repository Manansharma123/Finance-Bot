from pydantic import BaseModel, Field
from typing import Optional
from models.budget import BudgetCategory

class BudgetBase(BaseModel):
    category: BudgetCategory
    amount: float = Field(..., ge=50, le=1000, description="Budget amount between 50 and 1000")
    month: int  # 1-12
    year: int

class BudgetCreate(BudgetBase):
    pass

class BudgetUpdate(BaseModel):
    category: Optional[BudgetCategory] = None
    amount: Optional[float] = Field(None, ge=50, le=1000, description="Budget amount between 50 and 1000")
    month: Optional[int] = None
    year: Optional[int] = None

class BudgetInDB(BudgetBase):
    id: int
    
    class Config:
        from_attributes = True