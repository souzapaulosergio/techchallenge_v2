from sqlalchemy import Column, Integer, String, Float, BigInteger
from app.core.database import Base

class TickerModel(Base):
    __tablename__ = "tickers"

    id = Column(Integer, primary_key=True, index=True)
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    price = Column(Float)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    volume = Column(BigInteger)
    date = Column(String)