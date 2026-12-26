import datetime 
from sqlalchemy import Date, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column 
from app.database import Base 


class Transaction(Base) : 
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    date: Mapped[datetime.date] = mapped_column(Date, nullable = False, index = True)
    type: Mapped[str] = mapped_column(String(20), nullable = False, index =True)
    category: Mapped[str] = mapped_column(String(100), nullable = False, index = True) 
    amount : Mapped[float] = mapped_column(Float, nullable = False)

    payment_method : Mapped[str|None] = mapped_column(String(50),nullable =True, default = "Cash")
    note : Mapped[str|None] = mapped_column(Text, nullable = True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default= lambda: datetime.datetime.now(datetime.timezone.utc),
    )

