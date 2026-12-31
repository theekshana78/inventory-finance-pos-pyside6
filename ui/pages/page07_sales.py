from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page07_sales_repo import Page07SalesRepo


class Page07SalesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page07SalesRepo()
        self.current_date = ""
        self._updating = False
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

        title = QLabel("🛍 PAGE 7: MY SALE ANALYTICS")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Track personal sales quantities, selling prices, item costs, and profit margins")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── 4 KPI Cards ─────────────────────────────────────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_qty_val = self._make_kpi(kpi_row, "MY SALE QTY & VALUE", "0 Qty | Rs. 0.00", "#0284C7")
        self.lbl_profit = self._make_kpi(kpi_row, "MY NET PROFIT (Rs.)", "Rs. 0.00", "#059669")
        self.lbl_margin = self._make_kpi(kpi_row, "MY PROFIT MARGIN %", "0.00%", "#D97706")
        self.lbl_items_sold = self._make_kpi(kpi_row, "ITEMS SOLD BY ME", "0 Items Sold", "#7C3AED")
        content.addLayout(kpi_row)

        # ── Sales Table ─────────────────────────────────────────────
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Item Name", "Selling Price (Rs.)", "Cost Price (Rs.)",
            "My Sale Qty", "My Sale Value (Rs.)", "My Net Profit (Rs.)", "Profit Margin %"
        ])
        header = self.table.horizontalHeader()
        for col in range(7):
            header.setSectionResizeMode(col, QHeaderView.Stretch)
        header.setMinimumSectionSize(95)
        header.setDefaultAlignment(Qt.AlignCenter)
        header.setFixedHeight(40)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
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
        self.table.itemChanged.connect(self._on_cell_changed)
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
        rows = self.repo.get_my_sales_for_date(sales_date)
        self._updating = True
        self.table.setRowCount(0)
        for r in rows:
            self._append_row(r)
        self._updating = False
        self.recalculate_all()

    def _append_row(self, r: dict):
        row = self.table.rowCount()
        self.table.insertRow(row)

        name_it = QTableWidgetItem(r["name"])
        name_it.setData(Qt.UserRole, r["item_id"])
        name_it.setFlags(name_it.flags() & ~Qt.ItemIsEditable)
        name_it.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(row, 0, name_it)

        # Editable columns: Selling Price (col 1), Cost Price (col 2), My Sale Qty (col 3)
        self.table.setItem(row, 1, self._num_item(f"{r['selling_price']:.2f}", True))
        self.table.setItem(row, 2, self._num_item(f"{r['cost_price']:.2f}", True))
        self.table.setItem(row, 3, self._num_item(f"{r['my_sale_qty']:.0f}", True, bold=True))
        self.table.setItem(row, 4, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 5, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 6, self._num_item("0.00%", False, bold=True))

    def _num_item(self, text: str, editable: bool, bold: bool = False) -> QTableWidgetItem:
        it = QTableWidgetItem(text)
        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        if not editable:
            it.setFlags(it.flags() & ~Qt.ItemIsEditable)
        if bold:
            f = it.font()
            f.setBold(True)
            it.setFont(f)
        return it

    def _on_cell_changed(self, item: QTableWidgetItem):
        if self._updating:
            return
        if item.column() in (1, 2, 3):
            self.recalculate_all()
            self.save_data()  # <-- Edit කළ ගමන් DB එකට auto-save වෙනවා!

    def _to_float(self, row: int, col: int) -> float:
        it = self.table.item(row, col)
        if not it:
            return 0.0
        try:
            return float(it.text().replace(",", "").replace("%", "").strip())
        except ValueError:
            return 0.0

    def recalculate_all(self):
        self._updating = True
        tot_qty = tot_val = tot_profit = 0.0
        items_sold_count = 0

        for row in range(self.table.rowCount()):
            sell_price = self._to_float(row, 1)
            cost_price = self._to_float(row, 2)
            qty = self._to_float(row, 3)

            sale_val = sell_price * qty
            net_profit = (sell_price - cost_price) * qty
            margin_pct = (net_profit / sale_val * 100.0) if sale_val > 0 else 0.0

            if qty > 0:
                items_sold_count += 1
            tot_qty += qty
            tot_val += sale_val
            tot_profit += net_profit

            self.table.item(row, 4).setText(f"{sale_val:,.2f}")
            self.table.item(row, 5).setText(f"{net_profit:,.2f}")
            self.table.item(row, 6).setText(f"{margin_pct:.2f}%" if sale_val > 0 else "")

            # Color styling matching screenshot
            base_bg = "#FFFFFF" if row % 2 == 0 else "#F8FAFC"
            self.table.item(row, 0).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 1).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 1).setForeground(QBrush(QColor("#3730A3")))  # Indigo selling price
            self.table.item(row, 2).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 3).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 3).setForeground(QBrush(QColor("#0284C7")))  # Blue qty
            self.table.item(row, 4).setBackground(QBrush(QColor("#EFF6FF")))  # Soft blue sale value
            self.table.item(row, 4).setForeground(QBrush(QColor("#1D4ED8")))
            self.table.item(row, 5).setBackground(QBrush(QColor("#ECFDF5")))  # Soft green net profit
            self.table.item(row, 5).setForeground(QBrush(QColor("#047857" if net_profit >= 0 else "#DC2626")))
            self.table.item(row, 6).setBackground(QBrush(QColor("#FFFBEB")))  # Soft amber margin %
            self.table.item(row, 6).setForeground(QBrush(QColor("#B45309")))

        overall_margin = (tot_profit / tot_val * 100.0) if tot_val > 0 else 0.0
        self.lbl_qty_val.setText(f"{tot_qty:,.0f} Qty | Rs. {tot_val:,.2f}")
        self.lbl_profit.setText(f"Rs. {tot_profit:,.2f}")
        self.lbl_margin.setText(f"{overall_margin:.2f}%")
        self.lbl_items_sold.setText(f"{items_sold_count} Items Sold")
        self._updating = False

    def collect_rows(self) -> list[dict]:
        rows = []
        for row in range(self.table.rowCount()):
            rows.append({
                "item_id": self.table.item(row, 0).data(Qt.UserRole),
                "selling_price": self._to_float(row, 1),
                "cost_price": self._to_float(row, 2),
                "my_sale_qty": self._to_float(row, 3),
            })
        return rows

    def save_data(self):
        if not self.current_date:
            return
        self.repo.save_my_sales(self.current_date, self.collect_rows())