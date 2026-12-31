from database.connection import get_connection


class Page07BRouteRepo:
    def get_route_sales_for_date(self, sales_date: str) -> list[dict]:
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
                    COALESCE(r.issue_out_qty, 0.0) AS issue_out_qty,
                    COALESCE(r.returned_qty, 0.0) AS returned_qty
                FROM items i
                LEFT JOIN item_costs c ON c.item_id = i.id
                LEFT JOIN daily_route_sales r
                    ON r.item_id = i.id AND r.sales_date = ?
                WHERE i.is_active = 1
                ORDER BY i.sort_order ASC, i.id ASC
            """, (sales_date, sales_date)).fetchall()
            return [dict(r) for r in rows]

    def save_route_sales(self, sales_date: str, rows: list[dict]) -> None:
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

                conn.execute("""
                    INSERT INTO daily_route_sales (sales_date, item_id, issue_out_qty, returned_qty)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(sales_date, item_id) DO UPDATE SET
                        issue_out_qty = excluded.issue_out_qty,
                        returned_qty = excluded.returned_qty
                """, (sales_date, item_id, r["issue_out_qty"], r["returned_qty"]))