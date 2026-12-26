def create_page02_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_location_finance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,          -- YYYY-MM-DD
            location_id INTEGER NOT NULL,
            bills REAL NOT NULL DEFAULT 0.0,
            cheques REAL NOT NULL DEFAULT 0.0,
            early_credits REAL NOT NULL DEFAULT 0.0,
            returned REAL NOT NULL DEFAULT 0.0,
            UNIQUE(sales_date, location_id),
            FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE
        )
    """)