from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QInputDialog, QMessageBox, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush, QFont
from database.repositories.page01_inventory_repo import Page01InventoryRepo


class Page01InventoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page01InventoryRepo()
        self.current_date = ""
        self._updating = False
        self.setStyleSheet("background-color: #F4F6F9;")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(14)

        # ── Action Toolbar ──────────────────────────────────────────
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.btn_add = self._make_btn("+ Add Item", "#0284C7", "#0369A1")
        self.btn_del = self._make_btn("Delete Item", "#DC2626", "#B91C1C")
        self.btn_move_to = self._make_btn("↕ Move To...", "#6D28D9", "#5B21B6")
        self.btn_up = self._make_btn("▲ Move Up", "#334155", "#1E293B")
        self.btn_down = self._make_btn("▼ Move Down", "#334155", "#1E293B")

        self.btn_add.clicked.connect(self.add_item)
        self.btn_del.clicked.connect(self.delete_item)
        self.btn_move_to.clicked.connect(self.move_to_position)
        self.btn_up.clicked.connect(lambda: self.move_row(-1))
        self.btn_down.clicked.connect(lambda: self.move_row(1))

        for b in (self.btn_add, self.btn_del, self.btn_move_to, self.btn_up, self.btn_down):
            bar.addWidget(b)
        bar.addStretch()
        root.addLayout(bar)

        # ── Modern KPI Cards ────────────────────────────────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.lbl_total_sale = self._make_kpi_card(kpi_row, "TOTAL SALE", "Rs. 0.00", "#16A34A")
        self.lbl_my_sale = self._make_kpi_card(kpi_row, "TOTAL MY SALE VALUE", "Rs. 0.00", "#0284C7")
        self.lbl_stock_val = self._make_kpi_card(kpi_row, "TOTAL STOCK VALUE", "Rs. 0.00", "#1D4ED8")
        self.lbl_total_items = self._make_kpi_card(kpi_row, "TOTAL ITEMS", "0 Items", "#0F172A")
        root.addLayout(kpi_row)

        # ── Inventory Table (Matches Screenshot Layout & Style) ─────
        table_container = QFrame()
        table_container.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
            }
        """)
        tc_layout = QVBoxLayout(table_container)
        tc_layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Item Name", "Price (Rs.)", "Routine Stock", "New Stock",
            "Main Stock", "Final Stock", "Final Stock Value"
        ])

        # Clean column sizing & row height
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 7):
            header.setSectionResizeMode(col, QHeaderView.Fixed)
        self.table.setColumnWidth(1, 130)
        self.table.setColumnWidth(2, 130)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 130)
        self.table.setColumnWidth(5, 130)
        self.table.setColumnWidth(6, 165)

        header.setDefaultAlignment(Qt.AlignCenter)
        header.setFixedHeight(40)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setFocusPolicy(Qt.StrongFocus)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                border: none;
                gridline-color: #E2E8F0;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                color: #1E293B;
                selection-background-color: #DBEAFE;
                selection-color: #0F172A;
            }
            QTableWidget::item {
                padding: 4px 10px;
                border-bottom: 1px solid #E2E8F0;
            }
            QHeaderView::section {
                background-color: #0F172A;
                color: #F8FAFC;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                font-weight: 700;
                padding: 8px 10px;
                border: none;
                border-right: 1px solid #1E293B;
            }
            QScrollBar:vertical {
                border: none;
                background: #F1F5F9;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                min-height: 24px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.table.itemChanged.connect(self._on_cell_changed)
        tc_layout.addWidget(self.table)
        root.addWidget(table_container, 1)

    def _make_btn(self, text: str, bg: str, hover: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: #FFFFFF;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                font-weight: 600;
                padding: 8px 16px;
                border-radius: 5px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
            QPushButton:pressed {{
                background-color: {bg};
            }}
        """)
        return btn

    def _make_kpi_card(self, parent_layout, title: str, value: str, color: str) -> QLabel:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 6px;
            }
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)

        t = QLabel(title)
        t.setStyleSheet("""
            color: #64748B;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.5px;
            border: none;
            background: transparent;
        """)
        v = QLabel(value)
        v.setStyleSheet(f"""
            color: {color};
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 22px;
            font-weight: 800;
            border: none;
            background: transparent;
        """)
        lay.addWidget(t)
        lay.addWidget(v)
        parent_layout.addWidget(card, 1)
        return v

    # ── Data & Calculations ─────────────────────────────────────────
    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        rows = self.repo.get_inventory_for_date(sales_date)
        self._updating = True
        self.table.setRowCount(0)
        for row_data in rows:
            self._append_row(row_data)
        self._updating = False
        self.recalculate_all()

    def _append_row(self, r: dict):
        row = self.table.rowCount()
        self.table.insertRow(row)

        name_item = QTableWidgetItem(r["name"])
        name_item.setData(Qt.UserRole, r["item_id"])
        name_item.setData(Qt.UserRole + 1, float(r.get("sold_qty", 0.0)))
        name_item.setData(Qt.UserRole + 2, float(r.get("my_sale_qty", 0.0)))
        name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(row, 0, name_item)

        self.table.setItem(row, 1, self._num_item(f"{r['price']:.2f}", editable=True))
        self.table.setItem(row, 2, self._num_item(f"{r['routine_stock']:.0f}", editable=True))
        self.table.setItem(row, 3, self._num_item(f"{r['new_stock']:.0f}", editable=True))
        self.table.setItem(row, 4, self._num_item("0", editable=False, bold=True))
        self.table.setItem(row, 5, self._num_item("0", editable=False, bold=True))
        self.table.setItem(row, 6, self._num_item("0.00", editable=False, bold=True))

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
        if item.column() in (0, 1, 2, 3):
            if item.column() in (1, 2, 3):
                self.recalculate_all()
            self.save_data(silent=True)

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
        total_stock_value = 0.0
        total_sale_value = 0.0
        total_my_sale_value = 0.0

        for row in range(self.table.rowCount()):
            price = self._to_float(row, 1)
            routine = self._to_float(row, 2)
            new_stk = self._to_float(row, 3)
            sold_qty = float(self.table.item(row, 0).data(Qt.UserRole + 1) or 0.0)
            my_sale_qty = float(self.table.item(row, 0).data(Qt.UserRole + 2) or 0.0)

            main_stk = routine + new_stk
            final_stk = main_stk - sold_qty
            final_val = final_stk * price

            total_stock_value += final_val
            total_sale_value += sold_qty * price
            total_my_sale_value += my_sale_qty * price

            self.table.item(row, 4).setText(f"{main_stk:,.0f}")
            self.table.item(row, 5).setText(f"{final_stk:,.0f}")
            self.table.item(row, 6).setText(f"{final_val:,.2f}")

            # Soft red highlight for zero/negative stock, subtle alternating rows otherwise
            is_zero = final_stk <= 0
            if is_zero:
                bg = QBrush(QColor("#FEE2E2"))
                fg = QBrush(QColor("#B91C1C"))
            else:
                bg = QBrush(QColor("#FFFFFF" if row % 2 == 0 else "#F8FAFC"))
                fg = QBrush(QColor("#0F172A"))

            for col in range(7):
                cell = self.table.item(row, col)
                cell.setBackground(bg)
                cell.setForeground(fg)
                if is_zero:
                    f = cell.font()
                    f.setBold(True)
                    cell.setFont(f)
                else:
                    f = cell.font()
                    f.setBold(col in (4, 5, 6))
                    cell.setFont(f)

        self.lbl_stock_val.setText(f"Rs. {total_stock_value:,.2f}")
        self.lbl_total_sale.setText(f"Rs. {total_sale_value:,.2f}")
        self.lbl_my_sale.setText(f"Rs. {total_my_sale_value:,.2f}")
        self.lbl_total_items.setText(f"{self.table.rowCount()} Items")
        self._updating = False

    def collect_rows(self) -> list[dict]:
        rows = []
        for row in range(self.table.rowCount()):
            name_it = self.table.item(row, 0)
            rows.append({
                "item_id": name_it.data(Qt.UserRole),
                "name": name_it.text().strip(),
                "price": self._to_float(row, 1),
                "routine_stock": self._to_float(row, 2),
                "new_stock": self._to_float(row, 3),
                "sold_qty": float(name_it.data(Qt.UserRole + 1) or 0.0),
            })
        return rows

    def save_data(self, silent: bool = False):
        if not self.current_date:
            return
        self.repo.save_daily_inventory(self.current_date, self.collect_rows())
        if not silent:
            QMessageBox.information(self, "Saved", f"Inventory saved for {self.current_date}.")

    def add_item(self):
        name, ok = QInputDialog.getText(self, "Add Item", "Item Name:")
        if not ok or not name.strip():
            return
        price, ok = QInputDialog.getDouble(self, "Add Item", "Unit Price (Rs.):", 0.0, 0.0, 10000000.0, 2)
        if not ok:
            return
        try:
            self.save_data(silent=True)
            self.repo.add_item(name, price, self.current_date)
            self.load_date(self.current_date)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not add item:\n{e}")

    def delete_item(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 0).text()
        item_id = self.table.item(row, 0).data(Qt.UserRole)
        reply = QMessageBox.question(self, "Delete Item", f"Delete '{name}'?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.save_data(silent=True)
                self.repo.delete_item(item_id)
                self.load_date(self.current_date)
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not delete item:\n{e}")

    def _save_current_order(self):
        ids = [self.table.item(r, 0).data(Qt.UserRole) for r in range(self.table.rowCount())]
        self.repo.update_sort_orders(ids)

    def move_row(self, direction: int):
        row = self.table.currentRow()
        target = row + direction
        if row < 0 or target < 0 or target >= self.table.rowCount():
            return
        self._swap_rows(row, target)
        self.table.selectRow(target)
        self._save_current_order()
        self.recalculate_all()

    def move_to_position(self):
        row = self.table.currentRow()
        if row < 0:
            return
        pos, ok = QInputDialog.getInt(self, "Move To", "New Row Position (1..N):", row + 1, 1, self.table.rowCount())
        if not ok:
            return
        target = pos - 1
        step = 1 if target > row else -1
        while row != target:
            self._swap_rows(row, row + step)
            row += step
        self.table.selectRow(target)
        self._save_current_order()
        self.recalculate_all()

    def _swap_rows(self, r1: int, r2: int):
        self._updating = True
        for col in range(self.table.columnCount()):
            i1 = self.table.takeItem(r1, col)
            i2 = self.table.takeItem(r2, col)
            self.table.setItem(r1, col, i2)
            self.table.setItem(r2, col, i1)
        self._updating = False