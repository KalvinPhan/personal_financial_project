from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR/"data"

TEMPLATE_DIR = DATA_DIR/"templates"

FRONTEND_DIR = BASE_DIR/"frontend"

DATA_DIR.mkdir(parents= True, exist_ok= True)
TEMPLATE_DIR.mkdir(parents= True, exist_ok = True )

DB_PATH  = DATA_DIR/"finance.db" 

DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}" 

ALLOWED_EXCEL_EXTENSIONS ={".xlsx", ".xls"}

REQUIRED_EXCEL_COLUMNS = ["date", "type", "category", "amount"]

OPTIONAL_EXCEL_COLUMNS = ["payment_method", "note"]

VALID_TRANSACTION_TYPES = {"income", "expense"}

MAX_UPLOAD_SIZE_MB = 5
