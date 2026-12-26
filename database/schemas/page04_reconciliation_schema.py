def create_page04_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_cash_bank (
            sales_date TEXT PRIMARY KEY,          -- YYYY-MM-DD
            cash_in_hand REAL NOT NULL DEFAULT 0.0,
            bank_balance REAL NOT NULL DEFAULT 0.0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_account_bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,             -- YYYY-MM-DD
            bill_name TEXT NOT NULL,
            amount REAL NOT NULL DEFAULT 0.0,
            notes TEXT DEFAULT '',
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)