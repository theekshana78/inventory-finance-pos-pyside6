def create_page03_tables(cursor) -> None:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS item_costs (
            item_id INTEGER PRIMARY KEY,
            cost_price REAL NOT NULL DEFAULT 0.0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
        )
    """)