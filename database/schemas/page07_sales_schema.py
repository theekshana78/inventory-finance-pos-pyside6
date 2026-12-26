def create_page07_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_my_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,          -- YYYY-MM-DD
            item_id INTEGER NOT NULL,
            my_sale_qty REAL NOT NULL DEFAULT 0.0,
            UNIQUE(sales_date, item_id),
            FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
        )
    """)