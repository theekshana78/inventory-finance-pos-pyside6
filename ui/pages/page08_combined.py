from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page08_combined_repo import Page08CombinedRepo


class Page08CombinedWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page08CombinedRepo()
        self.current_date = ""
        self.setStyleSheet("background-color: #F4F6F9;")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Dark Header Banner ──────────────────────────────────────
        banner = QFrame()
        banner.setStyleSheet("background-color: #0B192C; border: none;")
        bl = QVBoxLayout(banner)
        bl.setContentsMargins(20, 14, 20, 14)
        bl.setSpacing(2)

        title = QLabel("📊 PAGE 8: COMBINED TOTAL SALES SUMMARY")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Combined total sales quantities, revenue, cost, and net profit from My Sale & Route Tracker")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── 4 KPI Cards (Matches Screenshot Order & Colors) ─────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_qty = self._make_kpi(kpi_row, "COMBINED QTY SOLD", "0 Units Sold", "#0284C7")
        self.lbl_rev = self._make_kpi(kpi_row, "COMBINED REVENUE (Rs.)", "Rs. 0.00", "#059669")
        self.lbl_cost = self._make_kpi(kpi_row, "COMBINED COST (Rs.)", "Rs. 0.00", "#E11D48")
        self.lbl_profit = self._make_kpi(kpi_row, "COMBINED NET PROFIT (Rs.)", "Rs. 0.00", "#7C3AED")
        content.addLayout(kpi_row)

        # ── Combined Sales Table ────────────────────────────────────
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Item Name", "My Sale Qty", "Route Sale Qty", "Combined Qty Sold",
            "Combined Revenue (Rs.)", "Combined Cost (Rs.)", "Combined Profit (Rs.)"
        ])
        header = self.table.horizontalHeader()
        for col in range(7):
            header.setSectionResizeMode(col, QHeaderView.Stretch)
        header.setMinimumSectionSize(105)
        header.setDefaultAlignment(Qt.AlignCenter)
        header.setFixedHeight(40)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF; border: none; gridline-color: #E2E8F0;
                font-family: 'Segoe UI'; font-size: 13px; color: #1E293B;
                selection-background-color: #DBEAFE; selection-color: #0F172A;
            }
            QTableWidget::item { padding: 4px 10px; border-bottom: 1px solid #E2E8F0; }
            QHeaderView::section {
                background-color: #0F172A; color: #F8FAFC; font-weight: 700;
                font-size: 12px; border: none; border-right: 1px solid #1E293B;
                padding: 4px 6px;
            }
        """)
        tc.addWidget(self.table)
        content.addWidget(table_card, 1)

        root.addLayout(content)

    def _make_kpi(self, parent, title: str, val: str, accent: str) -> QLabel:
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-bottom: 3px solid {accent};
                border-radius: 6px;
            }}
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)
        t = QLabel(title)
        t.setStyleSheet("color: #475569; font-size: 11px; font-weight: 700; border: none;")
        v = QLabel(val)
        v.setStyleSheet(f"color: {accent}; font-size: 20px; font-weight: 800; border: none;")
        lay.addWidget(t)
        lay.addWidget(v)
        parent.addWidget(card, 1)
        return v

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        rows = self.repo.get_combined_sales_for_date(sales_date)
        self.table.setRowCount(0)

        tot_qty = tot_rev = tot_cost = tot_profit = 0.0

        for idx, r in enumerate(rows):
            my_qty = float(r["my_sale_qty"])
            route_qty = float(r["route_sale_qty"])
            combined_qty = my_qty + route_qty
            sell_price = float(r["selling_price"])
            cost_price = float(r["cost_price"])

            rev = combined_qty * sell_price
            cost = combined_qty * cost_price
            profit = rev - cost

            tot_qty += combined_qty
            tot_rev += rev
            tot_cost += cost
            tot_profit += profit

            self.table.insertRow(idx)
            base_bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"

            it_name = QTableWidgetItem(r["name"])
            it_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            it_name.setBackground(QBrush(QColor(base_bg)))
            self.table.setItem(idx, 0, it_name)

            self.table.setItem(idx, 1, self._styled_item(f"{my_qty:,.0f}", base_bg, "#0284C7", False))
            self.table.setItem(idx, 2, self._styled_item(f"{route_qty:,.0f}", base_bg, "#7C3AED", False))
            self.table.setItem(idx, 3, self._styled_item(f"{combined_qty:,.0f}", base_bg, "#0F172A", True))
            self.table.setItem(idx, 4, self._styled_item(f"{rev:,.2f}", "#EFF6FF", "#1D4ED8", True))
            self.table.setItem(idx, 5, self._styled_item(f"{cost:,.2f}", "#FFF1F2", "#BE123C", False))
            self.table.setItem(
                idx, 6,
                self._styled_item(f"{profit:,.2f}", "#ECFDF5", "#047857" if profit >= 0 else "#DC2626", True)
            )

        self.lbl_qty.setText(f"{tot_qty:,.0f} Units Sold")
        self.lbl_rev.setText(f"Rs. {tot_rev:,.2f}")
        self.lbl_cost.setText(f"Rs. {tot_cost:,.2f}")
        self.lbl_profit.setText(f"Rs. {tot_profit:,.2f}")

    def _styled_item(self, text: str, bg: str, fg: str, bold: bool) -> QTableWidgetItem:
        it = QTableWidgetItem(text)
        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        it.setBackground(QBrush(QColor(bg)))
        it.setForeground(QBrush(QColor(fg)))
        if bold:
            f = it.font()
            f.setBold(True)
            it.setFont(f)
        return it

    def save_data(self):
        pass
