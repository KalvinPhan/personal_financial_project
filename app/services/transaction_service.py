from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session 

from app.models.transaction import Transaction 
from app.schemas.transaction import TransactionCreate, TransactionUpdate


def get_transactions(
        db:Session, 
        month:str|None = None,
        tx_type:str|None = None, 
        category: str|None = None, 
        search: str|None = None, 
) -> list[Transaction]: 
    stmt = select(Transaction)
    if month: 
        stmt = stmt.where(func.strftime("%Y-%m", Transaction.date) == month.strip())
    if tx_type: 
        stmt = stmt.where(Transaction.type  == tx_type.strip().lower())
    if category: 
        stmt = stmt.where( 
            func.lower(Transaction.category) == category.strip().lower() 
        )
    if search: 
        pattern = f"%{search.strip()}%"
        stmt = stmt.where( 
            or_(
                Transaction.note.ilike(pattern),
                Transaction.category.ilike(pattern),
            )
        )
    stmt =stmt.order_by(Transaction.date.desc(), Transaction.id.desc()) 
    return list(db.scalars(stmt).all())


def get_transaction_by_id(db:Session, transaction_id:int) -> Transaction|None: 
    """find 1 transaction by ID"""
    return db.get(Transaction, transaction_id)

def create_transaction(db:Session, data: TransactionCreate) -> Transaction: 
    """Create new 1 transaction and save to SQlite"""
    transaction = Transaction(**data.model_dump())
    db.add(transaction)
    db.commit() 
    db.refresh(transaction)
    return transaction
def create_transactions_bulk(db: Session, items:list[TransactionCreate]) -> int: 
    """save more transaction at the time (using when import in Excel)"""
    if not items: 
        return  0 
    records = [Transaction(**item.model_dump()) for item in items]
    db.add_all(records)
    db.commit()
    return len(records)

def update_transaction(
    db: Session, transaction_id: int, data: TransactionUpdate
) -> Transaction | None:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)
    return transaction
def delete_transaction(db: Session, transaction_id:int) -> bool: 
    transaction = db.get(Transaction, transaction_id)
    if transaction is None: 
        return False
    db.delete(transaction)
    db.commit() 
    return True