from database.connection import get_connection


class Page04ReconciliationRepo:
    def get_cash_bank(self, sales_date: str) -> dict:
        with get_connection() as conn:
            row = conn.execute("""
                SELECT cash_in_hand, bank_balance
                FROM daily_cash_bank
                WHERE sales_date = ?
            """, (sales_date,)).fetchone()
            if row:
                return dict(row)

            # ඒ දවසට row එකක් නැත්නම්, කලින් තිබුණු අන්තිම Cash & Bank balance එක ගන්න
            prev_row = conn.execute("""
                SELECT cash_in_hand, bank_balance
                FROM daily_cash_bank
                WHERE sales_date < ?
                ORDER BY sales_date DESC
                LIMIT 1
            """, (sales_date,)).fetchone()
            if prev_row:
                return dict(prev_row)

            return {"cash_in_hand": 0.0, "bank_balance": 0.0}

    def save_cash_bank(self, sales_date: str, cash_in_hand: float, bank_balance: float) -> None:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO daily_cash_bank (sales_date, cash_in_hand, bank_balance, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(sales_date) DO UPDATE SET
                    cash_in_hand = excluded.cash_in_hand,
                    bank_balance = excluded.bank_balance,
                    updated_at = CURRENT_TIMESTAMP
            """, (sales_date, cash_in_hand, bank_balance))

    def get_bills(self, sales_date: str) -> list[dict]:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT id, bill_name, amount, notes, sort_order
                FROM daily_account_bills
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (sales_date,)).fetchall()
            return [dict(r) for r in rows]

    def save_bills(self, sales_date: str, bills: list[dict]) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM daily_account_bills WHERE sales_date = ?", (sales_date,))
            for idx, b in enumerate(bills, start=1):
                bill_name = b.get("bill_name", "").strip()
                if not bill_name:
                    continue
                conn.execute("""
                    INSERT INTO daily_account_bills (sales_date, bill_name, amount, notes, sort_order)
                    VALUES (?, ?, ?, ?, ?)
                """, (sales_date, bill_name, b["amount"], b.get("notes", ""), idx))

    def get_stock_value_p1(self, sales_date: str) -> float:
        """Page 1 TOTAL STOCK VALUE = SUM(Final Stock * Price)."""
        with get_connection() as conn:
            row = conn.execute("""
                SELECT COALESCE(SUM(
                    (
                        (COALESCE(d.routine_stock, 0) + COALESCE(d.new_stock, 0))
                        - (COALESCE(s.my_sale_qty, 0) + (COALESCE(r.issue_out_qty, 0) - COALESCE(r.returned_qty, 0)))
                    ) * COALESCE(d.price, i.unit_price)
                ), 0.0) AS total_stock_val
                FROM items i
                LEFT JOIN daily_inventory d ON d.item_id = i.id AND d.sales_date = ?
                LEFT JOIN daily_my_sales s ON s.item_id = i.id AND s.sales_date = ?
                LEFT JOIN daily_route_sales r ON r.item_id = i.id AND r.sales_date = ?
                WHERE i.is_active = 1
            """, (sales_date, sales_date, sales_date)).fetchone()
            return float(row["total_stock_val"] if row else 0.0)

    def get_loc_finance_p2(self, sales_date: str) -> float:
        """Page 2 total net route balance = SUM(bills - (cheques + early_credits + returned))."""
        try:
            with get_connection() as conn:
                row = conn.execute("""
                    SELECT COALESCE(SUM(bills - (cheques + early_credits + returned)), 0.0) AS total_loc
                    FROM daily_location_finance
                    WHERE sales_date = ?
                """, (sales_date,)).fetchone()
                return float(row["total_loc"] if row else 0.0)
        except Exception:
            return 0.0

    def carry_forward_to_next_day(self, from_date: str, to_date: str) -> None:
        """Copies Cash & Bank (updates target date) and adds any missing MY A/C BILLS."""
        with get_connection() as conn:
            # 1. Copy/Update Cash & Bank to to_date
            src_cb = conn.execute(
                "SELECT cash_in_hand, bank_balance FROM daily_cash_bank WHERE sales_date = ?",
                (from_date,)
            ).fetchone()
            if src_cb:
                conn.execute("""
                    INSERT INTO daily_cash_bank (sales_date, cash_in_hand, bank_balance, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(sales_date) DO UPDATE SET
                        cash_in_hand = excluded.cash_in_hand,
                        bank_balance = excluded.bank_balance,
                        updated_at = CURRENT_TIMESTAMP
                """, (to_date, src_cb["cash_in_hand"], src_cb["bank_balance"]))

            # 2. Add ONLY missing bills to to_date (keeps existing target edits safe!)
            src_bills = conn.execute("""
                SELECT bill_name, amount, notes, sort_order
                FROM daily_account_bills
                WHERE sales_date = ?
                ORDER BY sort_order ASC, id ASC
            """, (from_date,)).fetchall()
            for b in src_bills:
                exists = conn.execute(
                    "SELECT 1 FROM daily_account_bills WHERE sales_date = ? AND bill_name = ?",
                    (to_date, b["bill_name"])
                ).fetchone()
                if not exists:
                    conn.execute("""
                        INSERT INTO daily_account_bills (sales_date, bill_name, amount, notes, sort_order)
                        VALUES (?, ?, ?, ?, ?)
                    """, (to_date, b["bill_name"], b["amount"], b["notes"], b["sort_order"]))
            conn.commit()