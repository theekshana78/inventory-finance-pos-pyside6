from database.connection import get_connection


class Page09CumulativeRepo:
    def get_cumulative_sales(self, from_date: str, to_date: str, item_filter: str = "") -> list[dict]:
        search = f"%{item_filter.strip()}%"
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
                    COALESCE(
                        (SELECT SUM(s.my_sale_qty) FROM daily_my_sales s
                         WHERE s.item_id = i.id AND s.sales_date BETWEEN ? AND ?),
                        0.0
                    ) AS my_sale_qty,
                    COALESCE(
                        (SELECT SUM(r.issue_out_qty - r.returned_qty) FROM daily_route_sales r
                         WHERE r.item_id = i.id AND r.sales_date BETWEEN ? AND ?),
                        0.0
                    ) AS route_sale_qty
                FROM items i
                WHERE i.is_active = 1
                  AND (? = '' OR LOWER(i.name) LIKE LOWER(?))
                ORDER BY i.sort_order ASC, i.id ASC
            """, (to_date, from_date, to_date, from_date, to_date, item_filter.strip(), search)).fetchall()
            return [dict(r) for r in rows]