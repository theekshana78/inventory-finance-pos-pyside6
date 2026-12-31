from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QInputDialog, QMessageBox, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page02_location_repo import Page02LocationRepo


class Page02LocationWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page02LocationRepo()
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

        title = QLabel("📍 PAGE 2: LOCATION FINANCE  COLLECTION ROUTE TRACKER")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Reconcile area sales collections, bills, cheques, cash received & net route balances")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── KPI Strip (4 Cards with Colored Bottom Border) ──────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_bills = self._make_kpi(kpi_row, "TOTAL AREA BILLS (Rs.)", "Rs. 0.00", "#0284C7")
        self.lbl_cheques = self._make_kpi(kpi_row, "TOTAL CHEQUES (Rs.)", "Rs. 0.00", "#7C3AED")
        self.lbl_credits = self._make_kpi(kpi_row, "TOTAL EARLY CREDITS (Rs.)", "Rs. 0.00", "#D97706")
        self.lbl_balance = self._make_kpi(kpi_row, "NET ROUTE BALANCE (Rs.)", "Rs. 0.00", "#059669")
        content.addLayout(kpi_row)

        # ── Toolbar Row ─────────────────────────────────────────────
        bar_frame = QFrame()
        bar_frame.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        bar = QHBoxLayout(bar_frame)
        bar.setContentsMargins(14, 10, 14, 10)
        bar.setSpacing(8)

        lbl_sec = QLabel("📍 Location Collection Areas  Route Financial Summary")
        lbl_sec.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        bar.addWidget(lbl_sec)
        bar.addStretch()

        self.btn_add = self._make_btn("+ ADD", "#4F46E5", "#4338CA", 95)
        self.btn_add_bill = self._make_btn("+ ADD BILL", "#0284C7", "#0369A1", 115)
        self.btn_del = self._make_btn("🗑 DELETE", "#DC2626", "#B91C1C", 105)
        self.btn_refresh = self._make_btn("↻", "#0D9488", "#0F766E", 52)

        self.btn_add.clicked.connect(self.add_location)
        self.btn_add_bill.clicked.connect(self.add_bill_to_selected)
        self.btn_del.clicked.connect(self.delete_location)
        self.btn_refresh.clicked.connect(lambda: self.load_date(self.current_date))

        for b in (self.btn_add, self.btn_add_bill, self.btn_del, self.btn_refresh):
            bar.addWidget(b)
        content.addWidget(bar_frame)

        # ── Location Table ──────────────────────────────────────────
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Location / Collection Area", "Bills (Rs.)", "Cheques (Rs.)",
            "Early Credits (Rs.)", "Returned (Rs.)", "Balance (Rs.)"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 6):
            header.setSectionResizeMode(col, QHeaderView.Fixed)
            self.table.setColumnWidth(col, 155)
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
                font-size: 13px; border: none; border-right: 1px solid #1E293B;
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

    def _make_btn(self, text: str, bg: str, hover: str, width: int) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedWidth(width)
        btn.setFixedHeight(36)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg}; color: #FFFFFF; font-weight: 700;
                font-size: 12px; border-radius: 4px; border: none;
            }}
            QPushButton:hover {{ background-color: {hover}; }}
        """)
        return btn

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        rows = self.repo.get_locations_for_date(sales_date)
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
        name_it.setData(Qt.UserRole, r["location_id"])
        name_it.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(row, 0, name_it)

        self.table.setItem(row, 1, self._num_item(f"{r['bills']:.2f}", True))
        self.table.setItem(row, 2, self._num_item(f"{r['cheques']:.2f}", True))
        self.table.setItem(row, 3, self._num_item(f"{r['early_credits']:.2f}", True))
        self.table.setItem(row, 4, self._num_item(f"{r['returned']:.2f}", True))
        self.table.setItem(row, 5, self._num_item("0.00", False, bold=True))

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
        if item.column() in (0, 1, 2, 3, 4):
            if item.column() in (1, 2, 3, 4):
                self.recalculate_all()
            self.save_data()

    def _to_float(self, row: int, col: int) -> float:
        it = self.table.item(row, col)
        if not it:
            return 0.0
        try:
            return float(it.text().replace(",", "").strip())
        except ValueError:
            return 0.0

    def recalculate_all(self):
        self._updating = True
        tot_bills = tot_cheques = tot_credits = tot_balance = 0.0

        for row in range(self.table.rowCount()):
            bills = self._to_float(row, 1)
            cheques = self._to_float(row, 2)
            credits = self._to_float(row, 3)
            returned = self._to_float(row, 4)
            balance = bills - (cheques + credits + returned)

            tot_bills += bills
            tot_cheques += cheques
            tot_credits += credits
            tot_balance += balance

            bal_cell = self.table.item(row, 5)
            bal_cell.setText(f"{balance:,.2f}")
            bal_cell.setForeground(QBrush(QColor("#059669" if balance >= 0 else "#DC2626")))

            bg = QBrush(QColor("#FFFFFF" if row % 2 == 0 else "#F8FAFC"))
            for col in range(6):
                self.table.item(row, col).setBackground(bg)

        self.lbl_bills.setText(f"Rs. {tot_bills:,.2f}")
        self.lbl_cheques.setText(f"Rs. {tot_cheques:,.2f}")
        self.lbl_credits.setText(f"Rs. {tot_credits:,.2f}")
        self.lbl_balance.setText(f"Rs. {tot_balance:,.2f}")
        self._updating = False

    def collect_rows(self) -> list[dict]:
        rows = []
        for row in range(self.table.rowCount()):
            name_it = self.table.item(row, 0)
            rows.append({
                "location_id": name_it.data(Qt.UserRole),
                "name": name_it.text().strip(),
                "bills": self._to_float(row, 1),
                "cheques": self._to_float(row, 2),
                "early_credits": self._to_float(row, 3),
                "returned": self._to_float(row, 4),
            })
        return rows

    def save_data(self):
        if not self.current_date:
            return
        self.repo.save_daily_locations(self.current_date, self.collect_rows())

    def add_location(self):
        name, ok = QInputDialog.getText(self, "Add Location", "Location / Collection Area Name:")
        if not ok or not name.strip():
            return
        try:
            self.save_data()
            self.repo.add_location(name, self.current_date)
            self.load_date(self.current_date)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not add location:\n{e}")

    def add_bill_to_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Location", "Please select a location row first.")
            return
        loc_name = self.table.item(row, 0).text()
        loc_id = self.table.item(row, 0).data(Qt.UserRole)
        amount, ok = QInputDialog.getDouble(self, "Add Bill", f"Add Bill Amount for {loc_name} (Rs.):", 0.0, 0.0, 100000000.0, 2)
        if not ok or amount <= 0:
            return
        self.save_data()
        self.repo.add_bill_amount(self.current_date, loc_id, amount)
        self.load_date(self.current_date)

    def delete_location(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 0).text()
        loc_id = self.table.item(row, 0).data(Qt.UserRole)
        if QMessageBox.question(self, "Delete", f"Delete location '{name}'?", QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.save_data()
            self.repo.delete_location(loc_id)
            self.load_date(self.current_date)