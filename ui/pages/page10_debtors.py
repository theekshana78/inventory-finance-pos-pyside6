from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QInputDialog, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page10_debtors_repo import Page10DebtorsRepo


class Page10DebtorsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page10DebtorsRepo()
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

        title = QLabel("💳 PAGE 10: CUSTOMER DEBTORS & CREDIT SETTLEMENTS")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Manage customer credit balances, today's payments received, remaining balances, shortage arrears, and overdue days")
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
        self.lbl_total_due = self._make_kpi(kpi_row, "TOTAL DEBT DUE (Rs.)", "Rs. 0.00", "#0284C7")
        self.lbl_paid_today = self._make_kpi(kpi_row, "PAID TODAY (Rs.)", "Rs. 0.00", "#059669")
        self.lbl_remaining = self._make_kpi(kpi_row, "REMAINING DEBT (Rs.)", "Rs. 0.00", "#E11D48")
        self.lbl_shortage = self._make_kpi(kpi_row, "SHORTAGE / ARREARS (Rs.)", "Rs. 0.00", "#D97706")
        content.addLayout(kpi_row)

        # ── Ledger Card ─────────────────────────────────────────────
        card = QFrame()
        card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)

        bar = QHBoxLayout()
        bar.setContentsMargins(14, 10, 14, 10)
        bar.setSpacing(8)
        lbl_t = QLabel("🧾 Customer Debtors & Credit Settlement Ledger")
        lbl_t.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 800; border: none;")

        self.btn_add = self._make_btn("+ Add Debtor", "#4F46E5", "#4338CA")
        self.btn_del = self._make_btn("🗑 Delete", "#E11D48", "#BE123C")
        self.btn_refresh = self._make_btn("↻ Refresh", "#0D9488", "#0F766E")

        self.btn_add.clicked.connect(self.add_debtor)
        self.btn_del.clicked.connect(self.delete_debtor)
        self.btn_refresh.clicked.connect(lambda: self.load_date(self.current_date))

        bar.addWidget(lbl_t)
        bar.addStretch()
        bar.addWidget(self.btn_add)
        bar.addWidget(self.btn_del)
        bar.addWidget(self.btn_refresh)
        cl.addLayout(bar)

        # ── Debtors Table (Includes Days Column) ────────────────────
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Customer Name",
            "Total Debt Due (Rs.)",
            "Paid Today (Rs.)",
            "Remaining Debt (Rs.)",
            "Shortage / Arrears (Rs.)",
            "Days"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in (1, 2, 3, 4):
            header.setSectionResizeMode(col, QHeaderView.Stretch)
        header.setSectionResizeMode(5, QHeaderView.Fixed)
        self.table.setColumnWidth(5, 110)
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
        cl.addWidget(self.table)
        content.addWidget(card, 1)

        root.addLayout(content)

    def _make_btn(self, text: str, bg: str, hover: str) -> QPushButton:
        b = QPushButton(text)
        b.setCursor(Qt.PointingHandCursor)
        b.setFixedHeight(34)
        b.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg}; color: #FFFFFF; font-weight: 700;
                font-size: 13px; padding: 0 16px; border-radius: 4px; border: none;
            }}
            QPushButton:hover {{ background-color: {hover}; }}
        """)
        return b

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

    def _parse_float(self, text: str) -> float:
        try:
            return float(str(text).replace(",", "").strip())
        except ValueError:
            return 0.0

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        rows = self.repo.get_debtors(sales_date)

        self._updating = True
        self.table.setRowCount(0)
        for r in rows:
            self._append_row(
                r["customer_name"],
                float(r["total_debt_due"]),
                float(r["paid_today"]),
                float(r["shortage_arrears"]),
                int(r.get("days_count", 0)),
                r.get("start_date") or sales_date
            )
        self._updating = False
        self.recalculate_all()

    def _append_row(self, name: str, due: float, paid: float, shortage: float, days: int, start_date: str):
        row = self.table.rowCount()
        self.table.insertRow(row)

        it_name = QTableWidgetItem(name)
        it_name.setData(Qt.UserRole, start_date)
        it_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(row, 0, it_name)

        self.table.setItem(row, 1, self._num_item(f"{due:.2f}", True))
        self.table.setItem(row, 2, self._num_item(f"{paid:.2f}", True))
        self.table.setItem(row, 3, self._num_item("0.00", False, bold=True))
        self.table.setItem(row, 4, self._num_item(f"{shortage:.2f}", True))
        self.table.setItem(row, 5, self._num_item(f"{days}", True, center=True, bold=True))

    def _num_item(self, text: str, editable: bool, bold: bool = False, center: bool = False) -> QTableWidgetItem:
        it = QTableWidgetItem(text)
        it.setTextAlignment(Qt.AlignCenter if center else (Qt.AlignRight | Qt.AlignVCenter))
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
        self.recalculate_all()
        self.save_data()

    def recalculate_all(self):
        self._updating = True
        tot_due = tot_paid = tot_rem = tot_short = 0.0

        for row in range(self.table.rowCount()):
            it_due = self.table.item(row, 1)
            it_paid = self.table.item(row, 2)
            it_short = self.table.item(row, 4)
            due = self._parse_float(it_due.text() if it_due else "0")
            paid = self._parse_float(it_paid.text() if it_paid else "0")
            shortage = self._parse_float(it_short.text() if it_short else "0")
            rem = max(0.0, due - paid)

            tot_due += due
            tot_paid += paid
            tot_rem += rem
            tot_short += shortage

            self.table.item(row, 3).setText(f"{rem:,.2f}")

            bg = "#FFFFFF" if row % 2 == 0 else "#F8FAFC"
            self.table.item(row, 0).setBackground(QBrush(QColor(bg)))
            self.table.item(row, 1).setBackground(QBrush(QColor(bg)))
            self.table.item(row, 1).setForeground(QBrush(QColor("#0284C7")))
            self.table.item(row, 2).setBackground(QBrush(QColor(bg)))
            self.table.item(row, 2).setForeground(QBrush(QColor("#059669")))
            self.table.item(row, 3).setBackground(QBrush(QColor("#FFF1F2" if rem > 0 else "#ECFDF5")))
            self.table.item(row, 3).setForeground(QBrush(QColor("#E11D48" if rem > 0 else "#059669")))
            self.table.item(row, 4).setBackground(QBrush(QColor(bg)))
            self.table.item(row, 4).setForeground(QBrush(QColor("#D97706")))
            self.table.item(row, 5).setBackground(QBrush(QColor("#EFF6FF")))
            self.table.item(row, 5).setForeground(QBrush(QColor("#1D4ED8")))

        self.lbl_total_due.setText(f"Rs. {tot_due:,.2f}")
        self.lbl_paid_today.setText(f"Rs. {tot_paid:,.2f}")
        self.lbl_remaining.setText(f"Rs. {tot_rem:,.2f}")
        self.lbl_shortage.setText(f"Rs. {tot_short:,.2f}")
        self._updating = False

    def add_debtor(self):
        name, ok = QInputDialog.getText(self, "Add Debtor", "Customer Name:")
        if not ok or not name.strip():
            return
        due, ok = QInputDialog.getDouble(self, "Add Debtor", "Total Debt Due (Rs.):", 0.0, 0.0, 100000000.0, 2)
        if not ok:
            return
        shortage, ok = QInputDialog.getDouble(self, "Add Debtor", "Shortage / Arrears (Rs.):", 0.0, 0.0, 100000000.0, 2)
        if not ok:
            return
        days, ok = QInputDialog.getInt(self, "Add Debtor", "Overdue Days:", 0, 0, 10000, 1)
        if not ok:
            days = 0

        self._updating = True
        self._append_row(name.strip(), due, 0.0, shortage, days, self.current_date)
        self._updating = False
        self.recalculate_all()
        self.save_data()

    def delete_debtor(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 0).text()
        reply = QMessageBox.question(self, "Delete Debtor", f"Delete '{name}'?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.table.removeRow(row)
            self.recalculate_all()
            self.save_data()

    def collect_debtors(self) -> list[dict]:
        rows = []
        for row in range(self.table.rowCount()):
            name_it = self.table.item(row, 0)
            if not name_it:
                continue
            it_days = self.table.item(row, 5)
            days_txt = (it_days.text() if it_days else "0").replace(",", "").strip()
            try:
                days_val = int(float(days_txt))
            except ValueError:
                days_val = 0
            it_due = self.table.item(row, 1)
            it_paid = self.table.item(row, 2)
            it_short = self.table.item(row, 4)
            rows.append({
                "customer_name": name_it.text().strip(),
                "total_debt_due": self._parse_float(it_due.text() if it_due else "0"),
                "paid_today": self._parse_float(it_paid.text() if it_paid else "0"),
                "shortage_arrears": self._parse_float(it_short.text() if it_short else "0"),
                "days_count": days_val,
                "start_date": name_it.data(Qt.UserRole) or self.current_date,
            })
        return rows

    def save_data(self):
        if not self.current_date:
            return
        self.repo.save_debtors(self.current_date, self.collect_debtors())