from datetime import datetime
from database.connection import get_connection


class Page10DebtorsRepo:
    def get_debtors(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT id, customer_name, total_debt_due, paid_today,
                       shortage_arrears, days_count, start_date, sort_order
                FROM daily_customer_debtors
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (sales_date,)).fetchall()
            return [dict(r) for r in rows]

    def save_debtors(self, sales_date: str, debtors: list[dict]) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM daily_customer_debtors WHERE sales_date = ?", (sales_date,))
            for idx, d in enumerate(debtors, start=1):
                customer_name = d.get("customer_name", "").strip()
                if not customer_name:
                    continue
                conn.execute("""
                    INSERT INTO daily_customer_debtors (
                        sales_date, customer_name, total_debt_due, paid_today,
                        shortage_arrears, days_count, start_date, sort_order
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    sales_date,
                    customer_name,
                    d["total_debt_due"],
                    d["paid_today"],
                    d["shortage_arrears"],
                    int(d.get("days_count", 0)),
                    d.get("start_date") or sales_date,
                    idx
                ))

    def carry_forward_to_next_day(self, from_date: str, to_date: str) -> None:
        """Adds any new Debtors to to_date with remaining balance, without overwriting existing target edits."""
        try:
            d_from = datetime.strptime(from_date, "%Y-%m-%d").date()
            d_to = datetime.strptime(to_date, "%Y-%m-%d").date()
            day_diff = max(0, (d_to - d_from).days)
        except ValueError:
            day_diff = 1

        with get_connection() as conn:
            src = conn.execute("""
                SELECT customer_name, total_debt_due, paid_today,
                       shortage_arrears, days_count, start_date, sort_order
                FROM daily_customer_debtors
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (from_date,)).fetchall()

            for r in src:
                exists = conn.execute(
                    "SELECT 1 FROM daily_customer_debtors WHERE sales_date = ? AND customer_name = ?",
                    (to_date, r["customer_name"])
                ).fetchone()
                if not exists:
                    remaining = max(0.0, float(r["total_debt_due"]) - float(r["paid_today"]))
                    new_days = int(r["days_count"]) + day_diff if remaining > 0 or float(r["shortage_arrears"]) > 0 else 0
                    conn.execute("""
                        INSERT INTO daily_customer_debtors (
                            sales_date, customer_name, total_debt_due, paid_today,
                            shortage_arrears, days_count, start_date, sort_order
                        )
                        VALUES (?, ?, ?, 0.0, ?, ?, ?, ?)
                    """, (
                        to_date,
                        r["customer_name"],
                        remaining,
                        r["shortage_arrears"],
                        new_days,
                        r["start_date"] or from_date,
                        r["sort_order"]
                    ))