from database.connection import get_connection


class Page01InventoryRepo:
    def get_inventory_for_date(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT
                    i.id AS item_id,
                    i.name,
                    i.sort_order,
                    COALESCE(d.price, i.unit_price) AS price,
                    COALESCE(d.routine_stock, 0) AS routine_stock,
                    COALESCE(d.new_stock, 0) AS new_stock,
                    COALESCE(s.my_sale_qty, 0) AS my_sale_qty,
                    COALESCE(s.my_sale_qty, 0) + (COALESCE(r.issue_out_qty, 0) - COALESCE(r.returned_qty, 0)) AS sold_qty
                FROM items i
                LEFT JOIN daily_inventory d
                    ON d.item_id = i.id AND d.sales_date = ?
                LEFT JOIN daily_my_sales s
                    ON s.item_id = i.id AND s.sales_date = ?
                LEFT JOIN daily_route_sales r
                    ON r.item_id = i.id AND r.sales_date = ?
                WHERE i.is_active = 1
                ORDER BY i.sort_order ASC, i.id ASC
            """, (sales_date, sales_date, sales_date)).fetchall()
            return [dict(r) for r in rows]

    def save_daily_inventory(self, sales_date: str, rows: list[dict]) -> None:
        with get_connection() as conn:
            for r in rows:
                conn.execute("""
                    UPDATE items SET name = ?, unit_price = ? WHERE id = ?
                """, (r["name"], r["price"], r["item_id"]))

                conn.execute("""
                    INSERT INTO daily_inventory (sales_date, item_id, price, routine_stock, new_stock, sold_qty)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(sales_date, item_id) DO UPDATE SET
                        price = excluded.price,
                        routine_stock = excluded.routine_stock,
                        new_stock = excluded.new_stock,
                        sold_qty = excluded.sold_qty
                """, (
                    sales_date, r["item_id"], r["price"],
                    r["routine_stock"], r["new_stock"], r.get("sold_qty", 0.0)
                ))
            conn.commit()

    def add_item(self, name: str, price: float, sales_date: str) -> int:
        with get_connection() as conn:
            max_order = conn.execute("SELECT COALESCE(MAX(sort_order), 0) FROM items").fetchone()[0]
            cur = conn.execute("""
                INSERT INTO items (name, unit_price, sort_order) VALUES (?, ?, ?)
            """, (name.strip(), price, max_order + 1))
            item_id = cur.lastrowid
            conn.execute("""
                INSERT INTO daily_inventory (sales_date, item_id, price, routine_stock, new_stock, sold_qty)
                VALUES (?, ?, ?, 0, 0, 0)
            """, (sales_date, item_id, price))
            conn.commit()
            return item_id

    def delete_item(self, item_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
            conn.commit()

    def update_sort_orders(self, ordered_item_ids: list[int]) -> None:
        with get_connection() as conn:
            for index, item_id in enumerate(ordered_item_ids, start=1):
                conn.execute("UPDATE items SET sort_order = ? WHERE id = ?", (index, item_id))
            conn.commit()

    def carry_forward_to_next_day(self, from_date: str, to_date: str) -> None:
        rows = self.get_inventory_for_date(from_date)
        with get_connection() as conn:
            for r in rows:
                main_stock = r["routine_stock"] + r["new_stock"]
                final_stock = main_stock - r["sold_qty"]
                conn.execute("""
                    INSERT INTO daily_inventory (sales_date, item_id, price, routine_stock, new_stock, sold_qty)
                    VALUES (?, ?, ?, ?, 0, 0)
                    ON CONFLICT(sales_date, item_id) DO UPDATE SET
                        price = excluded.price,
                        routine_stock = excluded.routine_stock
                """, (to_date, r["item_id"], r["price"], final_stock))
            conn.commit()