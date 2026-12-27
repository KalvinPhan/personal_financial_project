import datetime 
from io import BytesIO
from pathlib import Path

import pandas as pd

from sqlalchemy.orm import Session 

from app.config import ( 
    ALLOWED_EXCEL_EXTENSIONS,
    MAX_UPLOAD_SIZE_MB,
    OPTIONAL_EXCEL_COLUMNS,
    REQUIRED_EXCEL_COLUMNS,
    VALID_TRANSACTION_TYPES,
)

from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate
from app.services.transaction_service import create_transactions_bulk

def validate_excel_file(filename :str, content: bytes) -> None: 
    """check the bottom of file and the capacity file before read by pandas""" 
    ext = Path(filename).suffix.lower() 
    if ext not in ALLOWED_EXCEL_EXTENSIONS:
        allowed = ",".join(sorted(ALLOWED_EXCEL_EXTENSIONS))
        raise ValueError(f"Invalid file format '{ext}'.Allowed:{allowed}")
    if not content: 
        raise ValueError("Uploaded Excel file is empty") 
    max_bytes  = MAX_UPLOAD_SIZE_MB *1024*1024
    if len(content)  > max_bytes: 
        raise ValueError(f"File exceeds {MAX_UPLOAD_SIZE_MB}MB limit" )

def _parse_date(value:object) -> datetime.date: 
    if pd.isna(value): 
        raise ValueError("Date cannot be empty") 
    if isinstance(value,datetime.datetime): 
        return value.date() 
    if isinstance(value, datetime.date): 
        return value
    text = str(value).strip() 
    for fmt in("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try: 
            return datetime.datetime.strptime(text, fmt).date() 
        except ValueError: 
            continue
    raise ValueError(f"Invalid date format: '{text}'.USE YYYY-MM-DD or DD/MM/YYYY")

def _parse_amount(value:object) ->float: 
    if pd.isna(value): 
        raise ValueError("Amount cannot be empty") 
    cleaned = str(value).replace(",","").strip()
    try: 
        amount = float(cleaned)
    except ValueError as exc: 
        raise ValueError(f"Invalid amount:'{value}'")from exc 
    if amount <= 0: 
        raise ValueError("Amount must be greater than 0")
    return amount 
def import_transactions_from_excel(
        db: Session, filename:str, content:bytes) -> dict:
    validate_excel_file(filename, content)
    df = pd.read_excel(BytesIO(content))
    df.columns = [str(col).strip().lower() for col in df.columns]
    missing_cols = [col for col in REQUIRED_EXCEL_COLUMNS if col not in df.columns]
    if missing_cols: 
        raise ValueError(f"Missing required columns: {','.join(missing_cols)}")
    valid_items: list[TransactionCreate] = []
    errors: list[dict] = []
    for row_num, (_,row) in enumerate(df.iterrows(), start = 2): 
        if row.isna().all():
            continue
        try: 
            tx_date = _parse_date(row["date"])
            raw_type = "" if pd.isna(row["type"]) else str(row["type"]).strip().lower()
            if raw_type not in VALID_TRANSACTION_TYPES: 
                raise ValueError(
                    f"Invalid type'{raw_type}'(must be 'income' or 'expense')" 
                )
            raw_cat = "" if pd.isna(row["category"]) else str(row["category"]).strip()
            if not raw_cat: 
                raise ValueError("Category cannot be empty")
            tx_amount = _parse_amount(row["amount"])
            raw_pm =row.get("payment_method")
            payment_method = ( 
                "Cash"
                if pd.isna(raw_pm) or not str(raw_pm).strip()
                else str(raw_pm).strip()
            )
            raw_note = row.get("note")
            note = "" if pd.isna(raw_note) else str(raw_note).strip()
            item = TransactionCreate.model_validate(
                {
                    "date": tx_date,
                    "type": raw_type,
                    "category": raw_cat,
                    "amount" : tx_amount,
                    "payment_method": payment_method, 
                    "note": note, 
                }
            )
            valid_items.append(item)
        except Exception as exc: 
            errors.append({"row":row_num, "error":str(exc)})
    imported_count = create_transactions_bulk(db, valid_items) 
    return {
        "imported_count" : imported_count,
        "error_count" : len(errors),
        "errors": errors, 
    }
def export_transactions_to_excel(transaction:list[Transaction]) -> BytesIO: 
    all_columns = REQUIRED_EXCEL_COLUMNS + OPTIONAL_EXCEL_COLUMNS
    rows = [
        {
            "date":tx.date.isoformat(), 
            "type":tx.type,
            "category": tx.category, 
            "amount": tx.amount, 
            "payment_method": tx.payment_method or "Cash",
            "note": tx.note or "",
        }
        for tx in transaction
    ]
    df = pd.DataFrame(rows, columns = all_columns)
    output = BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0) 
    return output 
def generate_template_excel() -> BytesIO: 
    all_columns = REQUIRED_EXCEL_COLUMNS + OPTIONAL_EXCEL_COLUMNS
    sample_rows = [
        {
            "date":"2026-12-01",
            "type":"income",
            "category": "Salary", 
            "amount":  2000,
            "payment_method" : "Bank Transfer",
            "note" : "Monthly salary" 
        },
        {
            "date": "2026-12-02",
            "type":"expense", 
            "category": "Food", 
            "amount": 400, 
            "payment_method": "Cash", 
            "note": "Lunch",
        }
    ]
    df= pd.DataFrame(sample_rows, columns = all_columns)
    output = BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)
    return output