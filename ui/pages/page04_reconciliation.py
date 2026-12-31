from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QLineEdit, QInputDialog, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page04_reconciliation_repo import Page04ReconciliationRepo


class Page04ReconciliationWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page04ReconciliationRepo()
        self.current_date = ""
        self._updating = False
        self._stock_val_p1 = 0.0
        self._loc_finance_p2 = 0.0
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

        title = QLabel("💰 PAGE 4: CASH, BANK & BILLS RECONCILIATION CENTER")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Reconcile cash in hand, bank deposits, stock value, location totals, and company bills")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── 5 KPI Cards (Matches Screenshot Order & Colors) ─────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_stock_p1 = self._make_kpi(kpi_row, "STOCK VALUE (P1)", "Rs. 0.00", "#1D4ED8")
        self.lbl_loc_p2 = self._make_kpi(kpi_row, "LOC FINANCE (P2)", "Rs. 0.00", "#0284C7")
        self.lbl_cash_bank = self._make_kpi(kpi_row, "CASH & BANK", "Rs. 0.00", "#059669")
        self.lbl_bills = self._make_kpi(kpi_row, "MY A/C BILLS", "Rs. 0.00", "#E11D48")
        self.lbl_net_balance = self._make_kpi(kpi_row, "NET REMAINING BALANCE", "Rs. 0.00", "#047857", bg="#ECFDF5")
        content.addLayout(kpi_row)

        # ── Cash in Hand & Bank Balance Input Strip ─────────────────
        cb_card = QFrame()
        cb_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        cb = QHBoxLayout(cb_card)
        cb.setContentsMargins(16, 10, 16, 10)
        cb.setSpacing(14)

        lbl_cash = QLabel("💵 Cash in Hand (Rs.):")
        lbl_cash.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px; border: none;")
        self.txt_cash = QLineEdit("0.00")
        self.txt_cash.setFixedWidth(150)
        self.txt_cash.setFixedHeight(32)
        self.txt_cash.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF; color: #059669; font-weight: 700;
                border: 1px solid #94A3B8; border-radius: 4px; padding: 4px 10px; font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #059669; }
        """)
        self.txt_cash.textChanged.connect(self.recalculate_all)
        self.txt_cash.editingFinished.connect(self._on_cash_bank_changed)

        lbl_bank = QLabel("🏦 Bank Balance (Rs.):")
        lbl_bank.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px; border: none;")
        self.txt_bank = QLineEdit("0.00")
        self.txt_bank.setFixedWidth(150)
        self.txt_bank.setFixedHeight(32)
        self.txt_bank.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF; color: #1D4ED8; font-weight: 700;
                border: 1px solid #94A3B8; border-radius: 4px; padding: 4px 10px; font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #1D4ED8; }
        """)
        self.txt_bank.textChanged.connect(self.recalculate_all)
        self.txt_bank.editingFinished.connect(self._on_cash_bank_changed)

        cb.addWidget(lbl_cash)
        cb.addWidget(self.txt_cash)
        cb.addSpacing(12)
        cb.addWidget(lbl_bank)
        cb.addWidget(self.txt_bank)
        cb.addStretch()
        content.addWidget(cb_card)

        # ── Bills Section Header + Add/Delete Buttons ───────────────
        bills_card = QFrame()
        bills_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        bc = QVBoxLayout(bills_card)
        bc.setContentsMargins(0, 0, 0, 0)
        bc.setSpacing(0)

        bar = QHBoxLayout()
        bar.setContentsMargins(14, 10, 14, 10)
        bar.setSpacing(8)
        lbl_b_title = QLabel("🧾 MY A/C BILLS & EXPENSES")
        lbl_b_title.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 800; border: none;")

        self.btn_add = QPushButton("+ Add")
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.setFixedHeight(34)
        self.btn_add.setStyleSheet("""
            QPushButton {
                background-color: #0284C7; color: #FFFFFF; font-weight: 700;
                font-size: 13px; padding: 0 18px; border-radius: 4px; border: none;
            }
            QPushButton:hover { background-color: #0369A1; }
        """)
        self.btn_add.clicked.connect(self.add_bill)

        self.btn_del = QPushButton("🗑 Delete")
        self.btn_del.setCursor(Qt.PointingHandCursor)
        self.btn_del.setFixedHeight(34)
        self.btn_del.setStyleSheet("""
            QPushButton {
                background-color: #E11D48; color: #FFFFFF; font-weight: 700;
                font-size: 13px; padding: 0 18px; border-radius: 4px; border: none;
            }
            QPushButton:hover { background-color: #BE123C; }
        """)
        self.btn_del.clicked.connect(self.delete_bill)

        bar.addWidget(lbl_b_title)
        bar.addStretch()
        bar.addWidget(self.btn_add)
        bar.addWidget(self.btn_del)
        bc.addLayout(bar)

        # ── Bills Table ─────────────────────────────────────────────
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Bill / Expense Name", "Amount (Rs.)", "Description / Notes"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        self.table.setColumnWidth(1, 200)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setDefaultAlignment(Qt.AlignCenter)
        header.setFixedHeight(38)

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
        self.table.itemChanged.connect(self._on_bill_changed)
        bc.addWidget(self.table)
        content.addWidget(bills_card, 1)

        root.addLayout(content)

    def _make_kpi(self, parent, title: str, val: str, accent: str, bg: str = "#FFFFFF") -> QLabel:
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid #E2E8F0;
                border-bottom: 3px solid {accent};
                border-radius: 6px;
            }}
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(4)
        t = QLabel(title)
        t.setStyleSheet("color: #475569; font-size: 11px; font-weight: 700; border: none; background: transparent;")
        v = QLabel(val)
        v.setStyleSheet(f"color: {accent}; font-size: 20px; font-weight: 800; border: none; background: transparent;")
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
        self._stock_val_p1 = self.repo.get_stock_value_p1(sales_date)
        self._loc_finance_p2 = self.repo.get_loc_finance_p2(sales_date)

        cb = self.repo.get_cash_bank(sales_date)
        bills = self.repo.get_bills(sales_date)

        self._updating = True
        self.txt_cash.setText(f"{cb['cash_in_hand']:.2f}")
        self.txt_bank.setText(f"{cb['bank_balance']:.2f}")
        self.table.setRowCount(0)
        for b in bills:
            self._append_bill_row(b["bill_name"], b["amount"], b.get("notes", ""))
        self._updating = False
        self.recalculate_all()

    def _append_bill_row(self, name: str, amount: float, notes: str):
        row = self.table.rowCount()
        self.table.insertRow(row)
        bg = QBrush(QColor("#FFFFFF" if row % 2 == 0 else "#F8FAFC"))

        it_name = QTableWidgetItem(name)
        it_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        it_name.setBackground(bg)
        self.table.setItem(row, 0, it_name)

        it_amt = QTableWidgetItem(f"{amount:.2f}")
        it_amt.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        it_amt.setForeground(QBrush(QColor("#E11D48")))
        it_amt.setBackground(bg)
        f = it_amt.font()
        f.setBold(True)
        it_amt.setFont(f)
        self.table.setItem(row, 1, it_amt)

        it_notes = QTableWidgetItem(notes)
        it_notes.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        it_notes.setBackground(bg)
        self.table.setItem(row, 2, it_notes)

    def _on_cash_bank_changed(self):
        if self._updating:
            return
        self.recalculate_all()
        self.save_data()

    def _on_bill_changed(self, item: QTableWidgetItem):
        if self._updating:
            return
        self.recalculate_all()
        self.save_data()

    def recalculate_all(self):
        cash = self._parse_float(self.txt_cash.text())
        bank = self._parse_float(self.txt_bank.text())
        cash_bank = cash + bank

        total_bills = 0.0
        for row in range(self.table.rowCount()):
            it = self.table.item(row, 1)
            if it:
                total_bills += self._parse_float(it.text())

        net_remaining = (self._stock_val_p1 + self._loc_finance_p2 + cash_bank) - total_bills

        self.lbl_stock_p1.setText(f"Rs. {self._stock_val_p1:,.2f}")
        self.lbl_loc_p2.setText(f"Rs. {self._loc_finance_p2:,.2f}")
        self.lbl_cash_bank.setText(f"Rs. {cash_bank:,.2f}")
        self.lbl_bills.setText(f"Rs. {total_bills:,.2f}")
        self.lbl_net_balance.setText(f"Rs. {net_remaining:,.2f}")

    def add_bill(self):
        name, ok = QInputDialog.getText(self, "Add Bill / Expense", "Bill / Expense Name:")
        if not ok or not name.strip():
            return
        amount, ok = QInputDialog.getDouble(self, "Add Bill / Expense", "Amount (Rs.):", 0.0, 0.0, 100000000.0, 2)
        if not ok:
            return
        notes, _ = QInputDialog.getText(self, "Add Bill / Expense", "Description / Notes (optional):")

        self._updating = True
        self._append_bill_row(name.strip(), amount, notes.strip())
        self._updating = False
        self.recalculate_all()
        self.save_data()

    def delete_bill(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 0).text()
        reply = QMessageBox.question(self, "Delete Bill", f"Delete '{name}'?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.table.removeRow(row)
            self.recalculate_all()
            self.save_data()

    def collect_bills(self) -> list[dict]:
        bills = []
        for row in range(self.table.rowCount()):
            name_it = self.table.item(row, 0)
            amt_it = self.table.item(row, 1)
            notes_it = self.table.item(row, 2)
            bills.append({
                "bill_name": name_it.text().strip() if name_it else "",
                "amount": self._parse_float(amt_it.text()) if amt_it else 0.0,
                "notes": notes_it.text().strip() if notes_it else "",
            })
        return bills

    def save_data(self):
        if not self.current_date:
            return
        cash = self._parse_float(self.txt_cash.text())
        bank = self._parse_float(self.txt_bank.text())
        self.repo.save_cash_bank(self.current_date, cash, bank)
        self.repo.save_bills(self.current_date, self.collect_bills())