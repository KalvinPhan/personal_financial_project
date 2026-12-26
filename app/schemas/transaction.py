import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class TransactionBase(BaseModel): 
    date: datetime.date
    type: Literal["income", "expense"] 
    category: str = Field(..., min_length= 1, max_length=100)
    amount: float = Field(..., gt= 0) 
    payment_method : str|None = Field(default = "Cash", max_length = 50)
    note: str|None = Field(default = None, max_length= 500)

class TransactionCreate(TransactionBase): 
    pass
class TransactionUpdate(BaseModel): 
    date: datetime.date|None= None
    type: Literal["income", "expense"] | None = None 
    category :str|None = Field (default=None, min_length= 1, max_length=100) 
    amount: float|None = Field(default = None, gt = 0 )
    payment_method: str|None = Field(default = None, max_length= 50)
    note: str|None = Field(default  = None, max_length= 500) 
class TransactionResponse(TransactionBase): 
    id:int
    created_at: datetime.datetime 
    model_config = ConfigDict(from_attributes = True)
    
