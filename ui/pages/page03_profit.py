from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page03_profit_repo import Page03ProfitRepo


class Page03ProfitWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page03ProfitRepo()
        self.current_date = ""
        self.mode = "accumulated"  # 'accumulated' or 'daily'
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

        title = QLabel("📊 PAGE 3: PROFIT MARGIN ANALYSIS MASTER CONSOLE (DAY-BY-DAY)")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Accumulated daily sales profits, cumulative unit margins, selling price, and net profitability matrix")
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
        self.lbl_profit = self._make_kpi(kpi_row, "TOTAL ACCUMULATED PROFIT (Rs.)", "Rs. 0.00", "#059669")
        self.lbl_revenue = self._make_kpi(kpi_row, "TOTAL ACCUMULATED REVENUE (Rs.)", "Rs. 0.00", "#2563EB")
        self.lbl_cost = self._make_kpi(kpi_row, "TOTAL ACCUMULATED COST (Rs.)", "Rs. 0.00", "#E11D48")
        self.lbl_margin = self._make_kpi(kpi_row, "OVERALL PROFIT MARGIN %", "0.00%", "#D97706")
        content.addLayout(kpi_row)

        # ── Toolbar Row ─────────────────────────────────────────────
        bar_frame = QFrame()
        bar_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        bar = QHBoxLayout(bar_frame)
        bar.setContentsMargins(14, 10, 14, 10)
        bar.setSpacing(8)

        lbl_sec = QLabel("▦ Item-wise Profitability Matrix")
        lbl_sec.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        self.lbl_subtitle = QLabel("(Accumulated up to --)")
        self.lbl_subtitle.setStyleSheet("color: #64748B; font-size: 12px; border: none;")
        bar.addWidget(lbl_sec)
        bar.addWidget(self.lbl_subtitle)
        bar.addStretch()

        self.btn_mode = QPushButton("▦ MODE: ACCUMULATED PROFIT")
        self.btn_mode.setCursor(Qt.PointingHandCursor)
        self.btn_mode.setFixedHeight(36)
        self.btn_mode.setStyleSheet("""
            QPushButton {
                background-color: #0D9488; color: #FFFFFF; font-weight: 700;
                font-size: 12px; padding: 0 16px; border-radius: 4px; border: none;
            }
            QPushButton:hover { background-color: #0F766E; }
        """)
        self.btn_mode.clicked.connect(self.toggle_mode)

        self.btn_refresh = QPushButton("↻")
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.setFixedSize(48, 36)
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5; color: #FFFFFF; font-weight: 700;
                font-size: 15px; border-radius: 4px; border: none;
            }
            QPushButton:hover { background-color: #4338CA; }
        """)
        self.btn_refresh.clicked.connect(lambda: self.load_date(self.current_date))

        bar.addWidget(self.btn_mode)
        bar.addWidget(self.btn_refresh)
        content.addWidget(bar_frame)

        # ── Profit Matrix Table (Fixed Column Fit) ──────────────────
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 9)
        self.table.setHorizontalHeaderLabels([
            "Item Name", "Selling Price", "Cost Price", "Unit Profit",
            "Qty Sold", "Total Cost", "Total Revenue", "Net Profit", "Margin %"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 9):
            header.setSectionResizeMode(col, QHeaderView.Stretch)
        header.setMinimumSectionSize(85)
        header.setDefaultAlignment(Qt.AlignCenter)
        header.setFixedHeight(40)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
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
        v.setStyleSheet(f"color: {accent}; font-size: 22px; font-weight: 800; border: none;")
        lay.addWidget(t)
        lay.addWidget(v)
        parent.addWidget(card, 1)
        return v

    def toggle_mode(self):
        if self.mode == "accumulated":
            self.mode = "daily"
            self.btn_mode.setText("▦ MODE: DAILY PROFIT")
            self.btn_mode.setStyleSheet("""
                QPushButton {
                    background-color: #2563EB; color: #FFFFFF; font-weight: 700;
                    font-size: 12px; padding: 0 16px; border-radius: 4px; border: none;
                }
                QPushButton:hover { background-color: #1D4ED8; }
            """)
        else:
            self.mode = "accumulated"
            self.btn_mode.setText("▦ MODE: ACCUMULATED PROFIT")
            self.btn_mode.setStyleSheet("""
                QPushButton {
                    background-color: #0D9488; color: #FFFFFF; font-weight: 700;
                    font-size: 12px; padding: 0 16px; border-radius: 4px; border: none;
                }
                QPushButton:hover { background-color: #0F766E; }
            """)
        self.load_date(self.current_date)

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        if self.mode == "accumulated":
            self.lbl_subtitle.setText(f"(Accumulated up to {sales_date})")
        else:
            self.lbl_subtitle.setText(f"(Daily for {sales_date})")

        rows = self.repo.get_profit_matrix(sales_date, self.mode)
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

        self.table.setItem(row, 1, self._num_item(f"{r['selling_price']:.2f}", False))
        # Only Cost Price (col 2) is editable directly on Page 3
        self.table.setItem(row, 2, self._num_item(f"{r['cost_price']:.2f}", True))
        self.table.setItem(row, 3, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 4, self._num_item(f"{r['qty_sold']:.0f}", False, bold=True))
        self.table.setItem(row, 5, self._num_item("0.00", False))
        self.table.setItem(row, 6, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 7, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 8, self._num_item("0.00%", False, bold=True))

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
        if item.column() == 2:
            self.recalculate_all()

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
        tot_profit = tot_revenue = tot_cost = 0.0

        for row in range(self.table.rowCount()):
            sell_price = self._to_float(row, 1)
            cost_price = self._to_float(row, 2)
            qty = self._to_float(row, 4)

            unit_profit = sell_price - cost_price
            row_cost = cost_price * qty
            row_rev = sell_price * qty
            row_profit = unit_profit * qty
            margin_pct = (unit_profit / sell_price * 100.0) if sell_price > 0 else 0.0

            tot_cost += row_cost
            tot_revenue += row_rev
            tot_profit += row_profit

            self.table.item(row, 3).setText(f"{unit_profit:,.2f}")
            self.table.item(row, 5).setText(f"{row_cost:,.2f}")
            self.table.item(row, 6).setText(f"{row_rev:,.2f}")
            self.table.item(row, 7).setText(f"{row_profit:,.2f}")
            self.table.item(row, 8).setText(f"{margin_pct:.2f}%")

            # Color tints matching screenshot
            base_bg = "#FFFFFF" if row % 2 == 0 else "#F8FAFC"
            self.table.item(row, 0).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 1).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 1).setForeground(QBrush(QColor("#3730A3")))  # Indigo selling price
            self.table.item(row, 2).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 3).setBackground(QBrush(QColor("#ECFDF5")))  # Soft green
            self.table.item(row, 3).setForeground(QBrush(QColor("#047857" if unit_profit >= 0 else "#DC2626")))
            self.table.item(row, 4).setBackground(QBrush(QColor(base_bg)))
            self.table.item(row, 5).setBackground(QBrush(QColor("#FFF1F2")))  # Soft rose cost
            self.table.item(row, 5).setForeground(QBrush(QColor("#BE123C")))
            self.table.item(row, 6).setBackground(QBrush(QColor("#EFF6FF")))  # Soft blue revenue
            self.table.item(row, 6).setForeground(QBrush(QColor("#1D4ED8")))
            self.table.item(row, 7).setBackground(QBrush(QColor("#ECFDF5")))  # Soft green net profit
            self.table.item(row, 7).setForeground(QBrush(QColor("#047857" if row_profit >= 0 else "#DC2626")))
            self.table.item(row, 8).setBackground(QBrush(QColor("#FFFBEB")))  # Soft amber margin %
            self.table.item(row, 8).setForeground(QBrush(QColor("#B45309")))

        overall_margin = (tot_profit / tot_revenue * 100.0) if tot_revenue > 0 else 0.0
        self.lbl_profit.setText(f"Rs. {tot_profit:,.2f}")
        self.lbl_revenue.setText(f"Rs. {tot_revenue:,.2f}")
        self.lbl_cost.setText(f"Rs. {tot_cost:,.2f}")
        self.lbl_margin.setText(f"{overall_margin:.2f}%")
        self._updating = False

    def collect_cost_rows(self) -> list[dict]:
        rows = []
        for row in range(self.table.rowCount()):
            rows.append({
                "item_id": self.table.item(row, 0).data(Qt.UserRole),
                "cost_price": self._to_float(row, 2),
            })
        return rows

    def save_data(self):
        self.repo.save_cost_prices(self.collect_cost_rows())