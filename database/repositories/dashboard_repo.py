from database.connection import get_connection
from database.repositories.page04_reconciliation_repo import Page04ReconciliationRepo
from database.repositories.page05_personal_repo import Page05PersonalRepo
from database.repositories.page10_debtors_repo import Page10DebtorsRepo


class DashboardRepo:
    def __init__(self):
        self.p4_repo = Page04ReconciliationRepo()
        self.p5_repo = Page05PersonalRepo()
        self.p10_repo = Page10DebtorsRepo()

    def get_summary(self, sales_date: str) -> dict:
        stock_val_p1 = self.p4_repo.get_stock_value_p1(sales_date)
        loc_val_p2 = self.p4_repo.get_loc_finance_p2(sales_date)
        cb = self.p4_repo.get_cash_bank(sales_date)
        cash_bank = float(cb["cash_in_hand"]) + float(cb["bank_balance"])
        bills = self.p4_repo.get_bills(sales_date)
        total_bills = sum(float(b["amount"]) for b in bills)
        p5_items = self.p5_repo.get_expenses(sales_date)
        total_personal = sum(float(x["amount"]) for x in p5_items)
        final_net = (stock_val_p1 + loc_val_p2 + cash_bank) - total_bills - total_personal

        debtors = self.p10_repo.get_debtors(sales_date)
        debtors_remaining = sum(max(0.0, float(d["total_debt_due"]) - float(d["paid_today"])) for d in debtors)
        debtors_shortage = sum(float(d["shortage_arrears"]) for d in debtors)
        debtors_due = sum(float(d["total_debt_due"]) for d in debtors)

        with get_connection() as conn:
            rows = conn.execute("""
                SELECT
                    i.name AS item_name,
                    (COALESCE(d.routine_stock, 0) + COALESCE(d.new_stock, 0)) AS start_stock,
                    COALESCE(s.my_sale_qty, 0) AS my_qty,
                    (COALESCE(r.issue_out_qty, 0) - COALESCE(r.returned_qty, 0)) AS route_qty,
                    COALESCE(d.price, i.unit_price) AS sell_price,
                    COALESCE(c.cost_price, 0.0) AS cost_price
                FROM items i
                LEFT JOIN daily_inventory d ON d.item_id = i.id AND d.sales_date = ?
                LEFT JOIN daily_my_sales s ON s.item_id = i.id AND s.sales_date = ?
                LEFT JOIN daily_route_sales r ON r.item_id = i.id AND r.sales_date = ?
                LEFT JOIN item_costs c ON c.item_id = i.id
                WHERE i.is_active = 1
            """, (sales_date, sales_date, sales_date)).fetchall()

        total_items = len(rows)
        low_stock = []
        top_sales = []
        direct_sale_amt = 0.0
        route_sale_amt = 0.0
        direct_units = 0.0
        route_units = 0.0
        gross_profit = 0.0

        for r in rows:
            my_q = float(r["my_qty"])
            rt_q = float(r["route_qty"])
            sell_p = float(r["sell_price"])
            cost_p = float(r["cost_price"])
            final_stock = float(r["start_stock"]) - (my_q + rt_q)

            if final_stock <= 5:
                low_stock.append({"name": r["item_name"], "final_stock": final_stock})

            direct_units += my_q
            route_units += rt_q
            direct_sale_amt += my_q * sell_p
            route_sale_amt += rt_q * sell_p

            comb_q = my_q + rt_q
            if comb_q > 0:
                rev = comb_q * sell_p
                prof = comb_q * (sell_p - cost_p) if cost_p > 0 else 0.0
                gross_profit += prof
                top_sales.append({"name": r["item_name"], "qty": comb_q, "revenue": rev})

        low_stock.sort(key=lambda x: x["final_stock"])
        top_sales.sort(key=lambda x: x["revenue"], reverse=True)

        total_sale = direct_sale_amt + route_sale_amt
        total_units = direct_units + route_units
        margin_pct = (gross_profit / total_sale * 100.0) if total_sale > 0 else 0.0

        return {
            "total_sale": total_sale,
            "direct_sale": direct_sale_amt,
            "route_sale": route_sale_amt,
            "gross_profit": gross_profit,
            "margin_pct": margin_pct,
            "total_units": total_units,
            "direct_units": direct_units,
            "route_units": route_units,
            "cash_bank": cash_bank,
            "stock_val_p1": stock_val_p1,
            "loc_val_p2": loc_val_p2,
            "total_bills": total_bills,
            "bills_count": len(bills),
            "total_personal": total_personal,
            "personal_count": len(p5_items),
            "final_net": final_net,
            "total_items": total_items,
            "low_stock": low_stock,
            "top_sales": top_sales[:6],
            "debtors_count": len(debtors),
            "debtors_due": debtors_due,
            "debtors_remaining": debtors_remaining,
            "debtors_shortage": debtors_shortage,
        }