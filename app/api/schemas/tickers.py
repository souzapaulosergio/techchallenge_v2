from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime

class TickerBase(BaseModel):
    symbol: str
    date: datetime
    open_price: float
    close_price: float
    high_price: float
    low_price: float
    volume: int

class TickerCreate(TickerBase):
    pass

class TickerResponse(TickerBase):
    id: int

    class Config:
        from_attributes = True

class TickerRequest(BaseModel):
    symbol: str