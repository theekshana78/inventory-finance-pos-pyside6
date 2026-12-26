def create_page01_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,          -- YYYY-MM-DD
            item_id INTEGER NOT NULL,
            price REAL NOT NULL DEFAULT 0.0,
            routine_stock REAL NOT NULL DEFAULT 0.0,
            new_stock REAL NOT NULL DEFAULT 0.0,
            sold_qty REAL NOT NULL DEFAULT 0.0,
            UNIQUE(sales_date, item_id),
            FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
        )
    """)