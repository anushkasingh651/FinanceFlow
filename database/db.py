
import sqlite3

from config import DATABASE_PATH, COMPANY_NAME, COMPANY_CODE
from pathlib import Path

def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    schema_path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r", encoding="utf-8") as file:
        schema = file.read()

    connection = get_connection()

    try:
        connection.executescript(schema)

        # Insert company information
        connection.execute(
            """
            INSERT OR IGNORE INTO company
            (company_name, company_code, country, currency)
            VALUES (?, ?, 'India', 'INR')
            """,
            (COMPANY_NAME, COMPANY_CODE)
        )

        # Initial chart of accounts
        accounts = [
            ("1000", "Cash and Bank", "Asset", "Debit"),
            ("1100", "Accounts Receivable", "Asset", "Debit"),
            ("1200", "Inventory", "Asset", "Debit"),
            ("1500", "Fixed Assets", "Asset", "Debit"),

            ("2000", "Accounts Payable", "Liability", "Credit"),
            ("2100", "Salary Payable", "Liability", "Credit"),
            ("2200", "Tax Payable", "Liability", "Credit"),

            ("3000", "Owner's Equity", "Equity", "Credit"),

            ("4000", "Sales Revenue", "Revenue", "Credit"),
            ("4100", "Service Revenue", "Revenue", "Credit"),

            ("5000", "Operating Expenses", "Expense", "Debit"),
            ("5100", "Salary Expenses", "Expense", "Debit"),
            ("5200", "Rent Expenses", "Expense", "Debit"),
            ("5300", "Utilities Expenses", "Expense", "Debit")
        ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO chart_of_accounts
            (account_code, account_name, account_type, normal_balance)
            VALUES (?, ?, ?, ?)
            """,
            accounts
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def fetch_all(query, params=()):
    connection = get_connection()

    try:
        cursor = connection.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()

def execute_query(query, params=()):
    connection = get_connection()

    try:
        cursor = connection.execute(query, params)
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()