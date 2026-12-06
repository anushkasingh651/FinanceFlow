import sqlite3
import threading
from pathlib import Path

from config import DATABASE_PATH, COMPANY_NAME, COMPANY_CODE

_INIT_LOCK = threading.Lock()


def get_connection():
    """Create a SQLite connection with a wait timeout."""
    db_path = Path(DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        str(db_path),
        timeout=60,
        check_same_thread=False
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 60000")

    return connection


def initialize_database():
    """Create tables and insert default company and chart of accounts."""
    schema_path = Path(__file__).parent / "schema.sql"

    if not schema_path.exists():
        raise FileNotFoundError(
            f"Database schema file not found: {schema_path}"
        )

    with _INIT_LOCK:
        connection = get_connection()

        try:
            connection.execute("PRAGMA journal_mode = WAL")

            schema = schema_path.read_text(encoding="utf-8")
            connection.executescript(schema)

            connection.execute(
                """
                INSERT OR IGNORE INTO company
                (company_name, company_code, country, currency)
                VALUES (?, ?, 'India', 'INR')
                """,
                (COMPANY_NAME, COMPANY_CODE)
            )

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
                ("5300", "Utilities Expenses", "Expense", "Debit"),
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


def fetch_one(query, params=()):
    connection = get_connection()

    try:
        cursor = connection.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None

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


def execute_transaction(queries):
    """Execute multiple SQL statements in one transaction."""
    connection = get_connection()

    try:
        results = []

        for query, params in queries:
            cursor = connection.execute(query, params)
            results.append(cursor.lastrowid)

        connection.commit()
        return results

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()