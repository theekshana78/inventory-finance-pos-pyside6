def create_page05_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_personal_expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,             -- YYYY-MM-DD
            title TEXT NOT NULL,
            amount REAL NOT NULL DEFAULT 0.0,
            notes TEXT DEFAULT '',
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)