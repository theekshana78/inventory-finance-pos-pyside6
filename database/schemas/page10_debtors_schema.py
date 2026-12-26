def create_page10_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_customer_debtors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,             -- YYYY-MM-DD
            customer_name TEXT NOT NULL,
            total_debt_due REAL NOT NULL DEFAULT 0.0,
            paid_today REAL NOT NULL DEFAULT 0.0,
            shortage_arrears REAL NOT NULL DEFAULT 0.0,
            days_count INTEGER NOT NULL DEFAULT 0,
            start_date TEXT,                      -- YYYY-MM-DD (optional reference)
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)