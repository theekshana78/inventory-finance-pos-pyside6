from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QInputDialog, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from database.repositories.page05_personal_repo import Page05PersonalRepo


class Page05PersonalWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page05PersonalRepo()
        self.current_date = ""
        self._updating = False
        self._p4_net_remaining = 0.0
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

        title = QLabel("🧾 PAGE 5: PERSONAL EXPENSES & DEBT MANAGER")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Record personal daily cash withdrawals, non-business expenses, and net balance impacts")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── 2 KPI Cards (Matches Screenshot Order & Colors) ─────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_total_p5 = self._make_kpi(
            kpi_row, "TOTAL PERSONAL EXPENSES (P5)", "Rs. 0.00", "#E11D48", bg="#FFFFFF"
        )
        self.lbl_final_net = self._make_kpi(
            kpi_row, "FINAL NET REMAINING BALANCE (AFTER PERSONAL EXPENSES)", "Rs. 0.00", "#059669", bg="#ECFDF5"
        )
        content.addLayout(kpi_row)

        # ── Personal Expenses Table Card ────────────────────────────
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
        lbl_t = QLabel("🏷 PERSONAL EXPENSES & DEBTS LIST")
        lbl_t.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 800; border: none;")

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
        self.btn_add.clicked.connect(self.add_expense)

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
        self.btn_del.clicked.connect(self.delete_expense)

        bar.addWidget(lbl_t)
        bar.addStretch()
        bar.addWidget(self.btn_add)
        bar.addWidget(self.btn_del)
        cl.addLayout(bar)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Expense / Person / Note Title", "Amount (Rs.)", "Additional Notes"])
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
        self.table.itemChanged.connect(self._on_cell_changed)
        cl.addWidget(self.table)
        content.addWidget(card, 1)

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
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)
        t = QLabel(title)
        t.setStyleSheet("color: #475569; font-size: 11px; font-weight: 700; border: none; background: transparent;")
        v = QLabel(val)
        v.setStyleSheet(f"color: {accent}; font-size: 22px; font-weight: 800; border: none; background: transparent;")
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
        self._p4_net_remaining = self.repo.get_p4_net_remaining(sales_date)
        items = self.repo.get_expenses(sales_date)

        self._updating = True
        self.table.setRowCount(0)
        for item in items:
            self._append_row(item["title"], item["amount"], item.get("notes", ""))
        self._updating = False
        self.recalculate_all()

    def _append_row(self, title: str, amount: float, notes: str):
        row = self.table.rowCount()
        self.table.insertRow(row)
        bg = QBrush(QColor("#FFFFFF" if row % 2 == 0 else "#F8FAFC"))

        it_t = QTableWidgetItem(title)
        it_t.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        it_t.setBackground(bg)
        self.table.setItem(row, 0, it_t)

        it_a = QTableWidgetItem(f"{amount:.2f}")
        it_a.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        it_a.setForeground(QBrush(QColor("#E11D48")))
        it_a.setBackground(bg)
        f = it_a.font()
        f.setBold(True)
        it_a.setFont(f)
        self.table.setItem(row, 1, it_a)

        it_n = QTableWidgetItem(notes)
        it_n.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        it_n.setBackground(bg)
        self.table.setItem(row, 2, it_n)

    def _on_cell_changed(self, item: QTableWidgetItem):
        if self._updating:
            return
        self.recalculate_all()
        self.save_data()

    def recalculate_all(self):
        total_p5 = 0.0
        for row in range(self.table.rowCount()):
            it = self.table.item(row, 1)
            if it:
                total_p5 += self._parse_float(it.text())

        final_net = self._p4_net_remaining - total_p5
        self.lbl_total_p5.setText(f"Rs. {total_p5:,.2f}")
        self.lbl_final_net.setText(f"Rs. {final_net:,.2f}")

    def add_expense(self):
        title, ok = QInputDialog.getText(self, "Add Expense / Debt", "Expense / Person / Note Title:")
        if not ok or not title.strip():
            return
        amount, ok = QInputDialog.getDouble(self, "Add Expense / Debt", "Amount (Rs.):", 0.0, 0.0, 100000000.0, 2)
        if not ok:
            return
        notes, _ = QInputDialog.getText(self, "Add Expense / Debt", "Additional Notes (optional):")

        self._updating = True
        self._append_row(title.strip(), amount, notes.strip())
        self._updating = False
        self.recalculate_all()
        self.save_data()

    def delete_expense(self):
        row = self.table.currentRow()
        if row < 0:
            return
        title = self.table.item(row, 0).text()
        reply = QMessageBox.question(self, "Delete", f"Delete '{title}'?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.table.removeRow(row)
            self.recalculate_all()
            self.save_data()

    def collect_items(self) -> list[dict]:
        items = []
        for row in range(self.table.rowCount()):
            t = self.table.item(row, 0)
            a = self.table.item(row, 1)
            n = self.table.item(row, 2)
            items.append({
                "title": t.text().strip() if t else "",
                "amount": self._parse_float(a.text()) if a else 0.0,
                "notes": n.text().strip() if n else "",
            })
        return items

    def save_data(self):
        if not self.current_date:
            return
        self.repo.save_expenses(self.current_date, self.collect_items())