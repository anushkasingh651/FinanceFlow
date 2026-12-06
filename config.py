
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

DATABASE_PATH = os.path.join(
    DATABASE_DIR,
    "financeflow.db"
)

COMPANY_NAME = "ABC Enterprises"

COMPANY_CODE = "ABC1"

CURRENCY = "INR"

APP_TITLE = "FinanceFlow"

APP_SUBTITLE = "Enterprise Finance Management System"

# Create required directories
for directory in [
    DATABASE_DIR,
    DATA_DIR,
    REPORTS_DIR
]:
    os.makedirs(directory, exist_ok=True)
