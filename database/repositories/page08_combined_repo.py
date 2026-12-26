from database.connection import get_connection


class Page08CombinedRepo:
    def get_combined_sales_for_date(self, sales_date: str) -> list[dict]:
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
                    COALESCE(s.my_sale_qty, 0.0) AS my_sale_qty,
                    COALESCE(r.issue_out_qty, 0.0) - COALESCE(r.returned_qty, 0.0) AS route_sale_qty
                FROM items i
                LEFT JOIN item_costs c ON c.item_id = i.id
                LEFT JOIN daily_my_sales s
                    ON s.item_id = i.id AND s.sales_date = ?
                LEFT JOIN daily_route_sales r
                    ON r.item_id = i.id AND r.sales_date = ?
                WHERE i.is_active = 1
                ORDER BY i.sort_order ASC, i.id ASC
            """, (sales_date, sales_date, sales_date)).fetchall()
            return [dict(r) for r in rows]