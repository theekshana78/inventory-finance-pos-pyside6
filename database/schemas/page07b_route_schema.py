def create_page07b_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_route_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sales_date TEXT NOT NULL,          -- YYYY-MM-DD
            item_id INTEGER NOT NULL,
            issue_out_qty REAL NOT NULL DEFAULT 0.0,
            returned_qty REAL NOT NULL DEFAULT 0.0,
            UNIQUE(sales_date, item_id),
            FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
        )
    """)