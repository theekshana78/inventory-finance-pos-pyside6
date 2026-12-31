from database.connection import get_connection


class Page07SalesRepo:
    def get_my_sales_for_date(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT
                    i.id AS item_id,
                    i.name,
                    COALESCE(
                        (SELECT d2.price FROM daily_inventory d2
                         WHERE d2.item_id = i.id AND d2.sales_date <= ?
                         ORDER BY d2.sales_date DESC LIMIT 1),
                        i.unit_price
                    ) AS selling_price,
                    COALESCE(c.cost_price, 0.0) AS cost_price,
                    COALESCE(s.my_sale_qty, 0.0) AS my_sale_qty
                FROM items i
                LEFT JOIN item_costs c ON c.item_id = i.id
                LEFT JOIN daily_my_sales s
                    ON s.item_id = i.id AND s.sales_date = ?
                WHERE i.is_active = 1
                ORDER BY i.sort_order ASC, i.id ASC
            """, (sales_date, sales_date)).fetchall()
            return [dict(r) for r in rows]

    def save_my_sales(self, sales_date: str, rows: list[dict]) -> None:
        with get_connection() as conn:
            # දැනට items table එකේ තියෙන valid item_id ටික විතරක් ගන්න
            valid_ids = {
                row["id"] for row in conn.execute("SELECT id FROM items").fetchall()
            }

            for r in rows:
                item_id = r["item_id"]
                if item_id not in valid_ids:
                    # Delete කරපු item එකක් නම් skip කරන්න (FOREIGN KEY error එක නවත්තන්න)
                    continue

                # 1. My Sale Qty save කරන්න
                conn.execute("""
                    INSERT INTO daily_my_sales (sales_date, item_id, my_sale_qty)
                    VALUES (?, ?, ?)
                    ON CONFLICT(sales_date, item_id) DO UPDATE SET
                        my_sale_qty = excluded.my_sale_qty
                """, (sales_date, item_id, r["my_sale_qty"]))

                # 2. Cost Price එක item_costs table එකට save කරන්න (Page 3 & 7B auto-sync)
                conn.execute("""
                    INSERT INTO item_costs (item_id, cost_price, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(item_id) DO UPDATE SET
                        cost_price = excluded.cost_price,
                        updated_at = CURRENT_TIMESTAMP
                """, (item_id, r["cost_price"]))

                # 3. Selling Price එක items & daily_inventory tables වලට save කරන්න
                if "selling_price" in r:
                    conn.execute("""
                        UPDATE items SET unit_price = ? WHERE id = ?
                    """, (r["selling_price"], item_id))

                    conn.execute("""
                        UPDATE daily_inventory
                        SET price = ?
                        WHERE item_id = ? AND sales_date = ?
                    """, (r["selling_price"], item_id, sales_date))