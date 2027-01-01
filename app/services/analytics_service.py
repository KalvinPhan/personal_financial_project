from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction 

def get_summary(db:Session
                , month:str | None = None, 
                year:int|None = None, ) -> dict: 
    stmt = select( 
        Transaction.type, 
        func.coalesce(func.sum(Transaction.amount), 0.0),
        func.count(Transaction.id),
    )
    if month: 
        stmt = stmt.where(func.strftime("%Y-%m", Transaction.date) == month.strip())
    elif year: 
        stmt = stmt.where(func.strftime("%Y", Transaction.date) == str(year))
    stmt = stmt.group_by(Transaction.type)

    total_income = 0.0 
    total_expense = 0.0 
    transaction_count = 0 
    for tx_type, total_amount, count in db.execute(stmt).all():
        transaction_count += int(count)
        if tx_type == "income":
            total_income += float(total_amount)
        elif tx_type == "expense":
            total_expense += float(total_amount)
    return{
        "total_income": round(total_income,2),
        "total_expense": round(total_expense,2),
        "balance": round(total_income - total_expense,2),
        "transaction_count": transaction_count,
    }
def get_monthly_stats(db:Session, year:int) -> list[dict]: 
    stmt = select( 
        func.strftime("%Y-%m", Transaction.date).label("month"),
        Transaction.type, 
        func.coalesce(func.sum(Transaction.amount), 0.0),
        ).where(func.strftime("%Y", Transaction.date) == str(year)).group_by("month", Transaction.type)
    monthly_map:dict[str, dict[str,float]] = {
        f"{year} - {m:02d}":{"income": 0.0, "expense":0.0}
        for m in range(1,13)
    }
    for month_key, tx_type,total_amount in db.execute(stmt).all(): 
        if month_key in monthly_map and tx_type in ("income", "expense"): 
            monthly_map[month_key][tx_type] = round(float(total_amount),2)
    return [
        {
            "month": month_key,
            "income": values["income"],
            "expense": values["expense"],
        }
        for month_key, values in monthly_map.items()
    ]
def get_category_stats(
        db: Session, 
        tx_type:str = "expense", 
        month:str | None = None,) -> list[dict]:
    normalized_type = tx_type.strip().lower() 
    stmt = select(
        Transaction.category, 
        func.coalesce(func.sum(Transaction.amount), 0.0).label("total"),
    ).where(Transaction.type == normalized_type)
    if month: 
        stmt = stmt.where(func.strftime("%Y-%m", Transaction.date) == month.strip())
    stmt = stmt.group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc())
    rows = db.execute(stmt).all() 
    grand_total = sum(float(total)for _, total in rows) 
    return [
        {
            "category":category,
            "total_amount":round(float(total),2), 
            "percentage":(round((float(total)/ grand_total) *100,2)) 
            if grand_total > 0 else 0.0,
        }
        for category, total in rows
    ]