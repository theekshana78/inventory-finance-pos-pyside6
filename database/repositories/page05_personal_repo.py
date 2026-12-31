from database.connection import get_connection
from database.repositories.page04_reconciliation_repo import Page04ReconciliationRepo


class Page05PersonalRepo:
    def __init__(self):
        self.p4_repo = Page04ReconciliationRepo()

    def get_expenses(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT id, title, amount, notes, sort_order
                FROM daily_personal_expenses
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (sales_date,)).fetchall()
            return [dict(r) for r in rows]

    def save_expenses(self, sales_date: str, items: list[dict]) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM daily_personal_expenses WHERE sales_date = ?", (sales_date,))
            for idx, item in enumerate(items, start=1):
                title = item.get("title", "").strip()
                if not title:
                    continue
                conn.execute("""
                    INSERT INTO daily_personal_expenses (sales_date, title, amount, notes, sort_order)
                    VALUES (?, ?, ?, ?, ?)
                """, (sales_date, title, item["amount"], item.get("notes", ""), idx))

    def get_p4_net_remaining(self, sales_date: str) -> float:
        """Page 4 NET REMAINING BALANCE = (Stock P1 + Loc P2 + Cash & Bank) - My A/C Bills."""
        stock_p1 = self.p4_repo.get_stock_value_p1(sales_date)
        loc_p2 = self.p4_repo.get_loc_finance_p2(sales_date)
        cb = self.p4_repo.get_cash_bank(sales_date)
        cash_bank = float(cb["cash_in_hand"]) + float(cb["bank_balance"])
        bills = self.p4_repo.get_bills(sales_date)
        total_bills = sum(float(b["amount"]) for b in bills)
        return (stock_p1 + loc_p2 + cash_bank) - total_bills

    def carry_forward_to_next_day(self, from_date: str, to_date: str) -> None:
        """Adds any new Personal Expenses to to_date without overwriting existing target edits."""
        with get_connection() as conn:
            src = conn.execute("""
                SELECT title, amount, notes, sort_order
                FROM daily_personal_expenses
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (from_date,)).fetchall()
            for r in src:
                exists = conn.execute(
                    "SELECT 1 FROM daily_personal_expenses WHERE sales_date = ? AND title = ?",
                    (to_date, r["title"])
                ).fetchone()
                if not exists:
                    conn.execute("""
                        INSERT INTO daily_personal_expenses (sales_date, title, amount, notes, sort_order)
                        VALUES (?, ?, ?, ?, ?)
                    """, (to_date, r["title"], r["amount"], r["notes"], r["sort_order"]))