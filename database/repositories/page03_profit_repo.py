from database.connection import get_connection


class Page03ProfitRepo:
    def get_profit_matrix(self, sales_date: str, mode: str = "accumulated") -> list[dict]:
        """
        mode == 'accumulated': sums sold_qty up to and including sales_date.
        mode == 'daily': sums sold_qty only for sales_date.
        """
        date_op = "<=" if mode == "accumulated" else "="
        with get_connection() as conn:
            rows = conn.execute(f"""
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
                    COALESCE(
                        (SELECT SUM(s.my_sale_qty) FROM daily_my_sales s
                         WHERE s.item_id = i.id AND s.sales_date {date_op} ?),
                        0.0
                    ) + COALESCE(
                        (SELECT SUM(r.issue_out_qty - r.returned_qty) FROM daily_route_sales r
                         WHERE r.item_id = i.id AND r.sales_date {date_op} ?),
                        0.0
                    ) AS qty_sold
                FROM items i
                LEFT JOIN item_costs c ON c.item_id = i.id
                WHERE i.is_active = 1
                ORDER BY i.sort_order ASC, i.id ASC
            """, (sales_date, sales_date, sales_date)).fetchall()
            return [dict(r) for r in rows]

    def save_cost_prices(self, rows: list[dict]) -> None:
        with get_connection() as conn:
            for r in rows:
                conn.execute("""
                    INSERT INTO item_costs (item_id, cost_price, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(item_id) DO UPDATE SET
                        cost_price = excluded.cost_price,
                        updated_at = CURRENT_TIMESTAMP
                """, (r["item_id"], r["cost_price"]))
            conn.commit()