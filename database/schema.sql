
PRAGMA foreign_keys = ON;

-- COMPANY
CREATE TABLE IF NOT EXISTS company (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    company_code TEXT NOT NULL UNIQUE,
    country TEXT DEFAULT 'India',
    currency TEXT DEFAULT 'INR',
    fiscal_year_start TEXT DEFAULT '04-01',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- CHART OF ACCOUNTS
CREATE TABLE IF NOT EXISTS chart_of_accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_code TEXT NOT NULL UNIQUE,
    account_name TEXT NOT NULL,
    account_type TEXT NOT NULL,
    normal_balance TEXT NOT NULL,
    is_active INTEGER DEFAULT 1
);

-- VENDORS
CREATE TABLE IF NOT EXISTS vendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_code TEXT NOT NULL UNIQUE,
    vendor_name TEXT NOT NULL,
    email TEXT,
    opening_balance REAL DEFAULT 0,
    status TEXT DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- CUSTOMERS
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_code TEXT NOT NULL UNIQUE,
    customer_name TEXT NOT NULL,
    email TEXT,
    opening_balance REAL DEFAULT 0,
    status TEXT DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- EMPLOYEES
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_code TEXT NOT NULL UNIQUE,
    employee_name TEXT NOT NULL,
    department TEXT,
    basic_salary REAL NOT NULL,
    status TEXT DEFAULT 'Active'
);

-- JOURNAL ENTRIES
CREATE TABLE IF NOT EXISTS journal_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_number TEXT NOT NULL UNIQUE,
    posting_date TEXT NOT NULL,
    reference_type TEXT NOT NULL,
    reference_id INTEGER,
    description TEXT,
    status TEXT DEFAULT 'Posted',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- JOURNAL ENTRY LINES
CREATE TABLE IF NOT EXISTS journal_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journal_id INTEGER NOT NULL,
    account_code TEXT NOT NULL,
    debit REAL DEFAULT 0,
    credit REAL DEFAULT 0,
    FOREIGN KEY (journal_id)
        REFERENCES journal_entries(id),
    FOREIGN KEY (account_code)
        REFERENCES chart_of_accounts(account_code)
);

-- VENDOR INVOICES
CREATE TABLE IF NOT EXISTS vendor_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL,
    vendor_id INTEGER NOT NULL,
    invoice_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'Pending',
    journal_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(vendor_id, invoice_number),
    FOREIGN KEY (vendor_id) REFERENCES vendors(id),
    FOREIGN KEY (journal_id) REFERENCES journal_entries(id)
);

-- CUSTOMER INVOICES
CREATE TABLE IF NOT EXISTS customer_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL UNIQUE,
    customer_id INTEGER NOT NULL,
    invoice_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'Pending',
    journal_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (journal_id) REFERENCES journal_entries(id)
);

-- PAYMENTS
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    payment_reference TEXT NOT NULL UNIQUE,
    payment_type TEXT NOT NULL,
    related_invoice_id INTEGER,
    payment_date TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'Completed'
);

-- PAYROLL
CREATE TABLE IF NOT EXISTS payroll (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    payroll_month TEXT NOT NULL,
    gross_salary REAL NOT NULL,
    deductions REAL DEFAULT 0,
    net_salary REAL NOT NULL,
    status TEXT DEFAULT 'Processed',
    journal_id INTEGER,
    UNIQUE(employee_id, payroll_month),
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (journal_id) REFERENCES journal_entries(id)
);

-- AUDIT LOG
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- TEST CASES
CREATE TABLE IF NOT EXISTS test_cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_name TEXT NOT NULL,
    expected_result TEXT,
    actual_result TEXT,
    status TEXT DEFAULT 'Not Run',
    executed_at TIMESTAMP
);

-- INDEXES
CREATE INDEX IF NOT EXISTS idx_journal_date
ON journal_entries(posting_date);

CREATE INDEX IF NOT EXISTS idx_vendor_invoice_status
ON vendor_invoices(status);

CREATE INDEX IF NOT EXISTS idx_customer_invoice_status
ON customer_invoices(status);
