from database.connection import get_connection


class Page02LocationRepo:
    def get_locations_for_date(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT
                    l.id AS location_id,
                    l.name,
                    COALESCE(d.bills, 0.0) AS bills,
                    COALESCE(d.cheques, 0.0) AS cheques,
                    COALESCE(d.early_credits, 0.0) AS early_credits,
                    COALESCE(d.returned, 0.0) AS returned
                FROM locations l
                LEFT JOIN daily_location_finance d
                    ON d.location_id = l.id AND d.sales_date = ?
                WHERE l.is_active = 1
                ORDER BY l.id ASC
            """, (sales_date,)).fetchall()
            return [dict(r) for r in rows]

    def save_daily_locations(self, sales_date: str, rows: list[dict]) -> None:
        with get_connection() as conn:
            valid_ids = {
                row["id"] for row in conn.execute("SELECT id FROM locations").fetchall()
            }
            for r in rows:
                loc_id = r["location_id"]
                if loc_id not in valid_ids:
                    continue
                conn.execute("UPDATE locations SET name = ? WHERE id = ?", (r["name"], loc_id))
                conn.execute("""
                    INSERT INTO daily_location_finance
                        (sales_date, location_id, bills, cheques, early_credits, returned)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(sales_date, location_id) DO UPDATE SET
                        bills = excluded.bills,
                        cheques = excluded.cheques,
                        early_credits = excluded.early_credits,
                        returned = excluded.returned
                """, (
                    sales_date, loc_id, r["bills"],
                    r["cheques"], r["early_credits"], r["returned"]
                ))

    def add_location(self, name: str, sales_date: str) -> int:
        with get_connection() as conn:
            cur = conn.execute("INSERT INTO locations (name) VALUES (?)", (name.strip(),))
            loc_id = cur.lastrowid
            conn.execute("""
                INSERT INTO daily_location_finance (sales_date, location_id, bills, cheques, early_credits, returned)
                VALUES (?, ?, 0, 0, 0, 0)
            """, (sales_date, loc_id))
            return loc_id

    def add_bill_amount(self, sales_date: str, location_id: int, amount: float) -> None:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO daily_location_finance (sales_date, location_id, bills, cheques, early_credits, returned)
                VALUES (?, ?, ?, 0, 0, 0)
                ON CONFLICT(sales_date, location_id) DO UPDATE SET
                    bills = daily_location_finance.bills + excluded.bills
            """, (sales_date, location_id, amount))

    def delete_location(self, location_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM locations WHERE id = ?", (location_id,))

    def carry_forward_to_next_day(self, from_date: str, to_date: str) -> None:
        rows = self.get_locations_for_date(from_date)
        with get_connection() as conn:
            for r in rows:
                conn.execute("""
                    INSERT INTO daily_location_finance
                        (sales_date, location_id, bills, cheques, early_credits, returned)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(sales_date, location_id) DO UPDATE SET
                        bills = excluded.bills,
                        cheques = excluded.cheques,
                        early_credits = excluded.early_credits,
                        returned = excluded.returned
                """, (
                    to_date,
                    r["location_id"],
                    r["bills"],
                    r["cheques"],
                    r["early_credits"],
                    r["returned"],
                ))