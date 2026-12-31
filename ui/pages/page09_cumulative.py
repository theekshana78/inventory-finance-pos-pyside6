from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QDateEdit, QLineEdit
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QBrush
from database.repositories.page09_cumulative_repo import Page09CumulativeRepo


class Page09CumulativeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page09CumulativeRepo()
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

        title = QLabel("📅 PAGE 9: CUMULATIVE SALES SUMMARY (DAY-BY-DAY)")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Day-by-day cumulative item sales across My Sale & Route Tracker over a selected date range")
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
        self.lbl_my_qty = self._make_kpi(kpi_row, "MY SALE QTY", "0", "#0284C7")
        self.lbl_route_qty = self._make_kpi(kpi_row, "ROUTE SALE QTY", "0", "#7C3AED")
        self.lbl_total_qty = self._make_kpi(kpi_row, "TOTAL QTY SOLD", "0", "#0F172A")
        self.lbl_total_price = self._make_kpi(kpi_row, "TOTAL PRICE (Rs.)", "Rs. 0.00", "#059669")
        content.addLayout(kpi_row)

        # ── Filter Bar (From / To / Item Filter / Refresh) ──────────
        filter_card = QFrame()
        filter_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        fb = QHBoxLayout(filter_card)
        fb.setContentsMargins(14, 10, 14, 10)
        fb.setSpacing(10)

        today = QDate.currentDate()
        first_of_month = QDate(today.year(), today.month(), 1)

        lbl_from = QLabel("From:")
        lbl_from.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px; border: none;")
        self.from_date = self._make_date_edit(first_of_month)

        lbl_to = QLabel("To:")
        lbl_to.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px; border: none;")
        self.to_date = self._make_date_edit(today)

        lbl_filter = QLabel("Item Filter:")
        lbl_filter.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px; border: none;")
        self.txt_filter = QLineEdit()
        self.txt_filter.setPlaceholderText("Search item name...")
        self.txt_filter.setFixedWidth(220)
        self.txt_filter.setFixedHeight(32)
        self.txt_filter.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF; color: #0F172A;
                border: 1px solid #CBD5E1; border-radius: 4px;
                padding: 4px 10px; font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #0284C7; }
        """)
        self.txt_filter.textChanged.connect(self.refresh_data)

        self.btn_refresh = QPushButton("↻ Refresh")
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.setFixedHeight(34)
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #0284C7; color: #FFFFFF; font-weight: 700;
                font-size: 13px; padding: 0 18px; border-radius: 4px; border: none;
            }
            QPushButton:hover { background-color: #0369A1; }
        """)
        self.btn_refresh.clicked.connect(self.refresh_data)

        fb.addWidget(lbl_from)
        fb.addWidget(self.from_date)
        fb.addSpacing(8)
        fb.addWidget(lbl_to)
        fb.addWidget(self.to_date)
        fb.addSpacing(8)
        fb.addWidget(lbl_filter)
        fb.addWidget(self.txt_filter)
        fb.addStretch()
        fb.addWidget(self.btn_refresh)
        content.addWidget(filter_card)

        # ── Cumulative Sales Table ──────────────────────────────────
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
        """)
        tc = QVBoxLayout(table_card)
        tc.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Item Name", "My Sale Qty", "Route Sale Qty",
            "Total Qty Sold", "Selling Price (Rs.)", "Total Price (Rs.)"
        ])
        header = self.table.horizontalHeader()
        for col in range(6):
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

    def _make_date_edit(self, qdate: QDate) -> QDateEdit:
        de = QDateEdit(qdate)
        de.setCalendarPopup(True)
        de.setDisplayFormat("MM/dd/yyyy")
        de.setMinimumWidth(135)
        de.setFixedHeight(32)
        de.setStyleSheet("""
            QDateEdit {
                background-color: #FFFFFF; color: #0F172A;
                border: 1px solid #CBD5E1; border-radius: 4px;
                padding: 4px 8px; font-size: 13px; font-weight: 600;
            }
            QDateEdit::drop-down { width: 22px; border: none; }
        """)
        cal = de.calendarWidget()
        cal.setMinimumSize(320, 240)
        cal.setGridVisible(True)
        cal.setVerticalHeaderFormat(cal.VerticalHeaderFormat.NoVerticalHeader)
        de.dateChanged.connect(self.refresh_data)
        return de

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

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        qdate = QDate.fromString(sales_date, "yyyy-MM-dd")
        if qdate.isValid():
            self.to_date.blockSignals(True)
            self.to_date.setDate(qdate)
            self.to_date.blockSignals(False)
            self.from_date.blockSignals(True)
            self.from_date.setDate(QDate(qdate.year(), qdate.month(), 1))
            self.from_date.blockSignals(False)
        self.refresh_data()

    def refresh_data(self):
        from_iso = self.from_date.date().toString("yyyy-MM-dd")
        to_iso = self.to_date.date().toString("yyyy-MM-dd")
        item_filter = self.txt_filter.text().strip()

        rows = self.repo.get_cumulative_sales(from_iso, to_iso, item_filter)
        self.table.setRowCount(0)

        tot_my_qty = tot_route_qty = tot_qty = tot_price = 0.0

        for idx, r in enumerate(rows):
            my_qty = float(r["my_sale_qty"])
            route_qty = float(r["route_sale_qty"])
            total_qty = my_qty + route_qty
            sell_price = float(r["selling_price"])
            row_total_price = total_qty * sell_price

            tot_my_qty += my_qty
            tot_route_qty += route_qty
            tot_qty += total_qty
            tot_price += row_total_price

            self.table.insertRow(idx)
            base_bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"

            it_name = QTableWidgetItem(r["name"])
            it_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            it_name.setBackground(QBrush(QColor(base_bg)))
            self.table.setItem(idx, 0, it_name)

            self.table.setItem(idx, 1, self._styled_item(f"{my_qty:,.0f}", base_bg, "#0284C7", False))
            self.table.setItem(idx, 2, self._styled_item(f"{route_qty:,.0f}", base_bg, "#7C3AED", False))
            self.table.setItem(idx, 3, self._styled_item(f"{total_qty:,.0f}", base_bg, "#0F172A", True))
            self.table.setItem(idx, 4, self._styled_item(f"{sell_price:,.2f}", base_bg, "#3730A3", False))
            self.table.setItem(idx, 5, self._styled_item(f"{row_total_price:,.2f}", "#ECFDF5", "#047857", True))

        self.lbl_my_qty.setText(f"{tot_my_qty:,.0f}")
        self.lbl_route_qty.setText(f"{tot_route_qty:,.0f}")
        self.lbl_total_qty.setText(f"{tot_qty:,.0f}")
        self.lbl_total_price.setText(f"Rs. {tot_price:,.2f}")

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
