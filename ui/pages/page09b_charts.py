from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QDateEdit, QScrollArea
)
from PySide6.QtCore import Qt, QDate, QRectF
from PySide6.QtGui import QPainter, QColor, QFont, QPen
from database.repositories.page09b_charts_repo import Page09BChartsRepo


class HorizontalSalesChart(QWidget):
    """Stacked horizontal bar chart: My Sale (Blue) vs Route Sale (Purple)."""
    def __init__(self):
        super().__init__()
        self.rows: list[dict] = []
        self.max_total = 10.0
        self.row_height = 34
        self.setMinimumHeight(200)

    def set_data(self, rows: list[dict]):
        self.rows = rows
        self.max_total = max(
            [float(r["my_sale_qty"]) + float(r["route_sale_qty"]) for r in rows] + [10.0]
        )
        total_h = max(240, len(rows) * self.row_height + 16)
        self.setMinimumHeight(total_h)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        left_pad = 150
        right_pad = 75
        bar_area_w = max(80, w - left_pad - right_pad)

        name_font = QFont("Segoe UI", 9)
        qty_font = QFont("Segoe UI", 9, QFont.Bold)

        for idx, r in enumerate(self.rows):
            y = idx * self.row_height + 6
            row_bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
            painter.fillRect(0, y, w, self.row_height - 2, QColor(row_bg))

            # Subtle divider
            painter.setPen(QPen(QColor("#E2E8F0"), 1))
            painter.drawLine(0, y + self.row_height - 2, w, y + self.row_height - 2)

            # Item Name
            painter.setFont(name_font)
            painter.setPen(QColor("#0F172A"))
            painter.drawText(
                QRectF(10, y, left_pad - 16, self.row_height - 2),
                Qt.AlignLeft | Qt.AlignVCenter,
                r["name"]
            )

            my_qty = float(r["my_sale_qty"])
            route_qty = float(r["route_sale_qty"])
            total_qty = my_qty + route_qty

            bar_y = y + 8
            bar_h = self.row_height - 18

            if self.max_total > 0 and total_qty > 0:
                my_w = (my_qty / self.max_total) * bar_area_w
                route_w = (route_qty / self.max_total) * bar_area_w

                if my_w > 0:
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor("#0284C7"))
                    painter.drawRoundedRect(QRectF(left_pad, bar_y, my_w, bar_h), 3, 3)

                if route_w > 0:
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor("#7C3AED"))
                    painter.drawRoundedRect(QRectF(left_pad + my_w, bar_y, route_w, bar_h), 3, 3)

            # Total Qty label on the right
            painter.setFont(qty_font)
            painter.setPen(QColor("#0F172A"))
            painter.drawText(
                QRectF(w - right_pad, y, right_pad - 12, self.row_height - 2),
                Qt.AlignRight | Qt.AlignVCenter,
                f"{total_qty:,.0f}" if total_qty > 0 else "0"
            )


class ChannelRevenueChart(QWidget):
    """Vertical bar chart comparing My Sale revenue vs Route Sale revenue."""
    def __init__(self):
        super().__init__()
        self.my_rev = 0.0
        self.route_rev = 0.0
        self.setMinimumHeight(280)

    def set_data(self, my_rev: float, route_rev: float):
        self.my_rev = my_rev
        self.route_rev = route_rev
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        left_pad = 58
        right_pad = 24
        top_pad = 24
        bottom_pad = 36
        chart_w = max(100, w - left_pad - right_pad)
        chart_h = max(100, h - top_pad - bottom_pad)

        max_val = max(self.my_rev, self.route_rev, 1000.0)

        # Horizontal grid lines (4 steps)
        grid_font = QFont("Segoe UI", 8)
        painter.setFont(grid_font)
        for i in range(5):
            val = max_val * (i / 4.0)
            y = top_pad + chart_h - (i / 4.0) * chart_h
            painter.setPen(QPen(QColor("#E2E8F0"), 1))
            painter.drawLine(left_pad, int(y), left_pad + chart_w, int(y))

            label = f"{val/1000:.1f}k" if val >= 1000 else f"{val:.0f}"
            painter.setPen(QColor("#64748B"))
            painter.drawText(QRectF(4, y - 10, left_pad - 10, 20), Qt.AlignRight | Qt.AlignVCenter, label)

        # Axes
        painter.setPen(QPen(QColor("#CBD5E1"), 1))
        painter.drawLine(left_pad, top_pad, left_pad, top_pad + chart_h)
        painter.drawLine(left_pad, top_pad + chart_h, left_pad + chart_w, top_pad + chart_h)

        # Two bars: My Sale & Route Sale
        bar_w = min(90, chart_w * 0.28)
        x1 = left_pad + chart_w * 0.28 - bar_w / 2
        x2 = left_pad + chart_w * 0.72 - bar_w / 2

        h1 = (self.my_rev / max_val) * chart_h if max_val > 0 else 0
        h2 = (self.route_rev / max_val) * chart_h if max_val > 0 else 0

        # My Sale bar (Blue)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#0284C7"))
        if h1 > 0:
            painter.drawRoundedRect(QRectF(x1, top_pad + chart_h - h1, bar_w, h1), 4, 4)

        # Route Sale bar (Purple)
        painter.setBrush(QColor("#7C3AED"))
        if h2 > 0:
            painter.drawRoundedRect(QRectF(x2, top_pad + chart_h - h2, bar_w, h2), 4, 4)

        # X-axis labels
        lbl_font = QFont("Segoe UI", 9, QFont.Bold)
        painter.setFont(lbl_font)
        painter.setPen(QColor("#0F172A"))
        painter.drawText(QRectF(x1 - 20, top_pad + chart_h + 8, bar_w + 40, 20), Qt.AlignCenter, "My Sale")
        painter.drawText(QRectF(x2 - 20, top_pad + chart_h + 8, bar_w + 40, 20), Qt.AlignCenter, "Route Sale")


class Page09BChartsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = Page09BChartsRepo()
        self.current_date = ""
        self.use_all_dates = False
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

        title = QLabel("📊 PAGE 9B: GRAPHICAL SALES ANALYTICS CHARTS")
        title.setStyleSheet("color: #FFFFFF; font-size: 18px; font-weight: 800; font-family: 'Segoe UI';")
        sub = QLabel("Visual comparison of item sales quantities, top/bottom selling items & revenue by channel")
        sub.setStyleSheet("color: #94A3B8; font-size: 12px; font-family: 'Segoe UI';")
        bl.addWidget(title)
        bl.addWidget(sub)
        root.addWidget(banner)

        # ── Content Wrapper ─────────────────────────────────────────
        content = QVBoxLayout()
        content.setContentsMargins(16, 12, 16, 12)
        content.setSpacing(12)

        # ── 3 KPI Cards ─────────────────────────────────────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.lbl_highest = self._make_kpi(kpi_row, "HIGHEST SELLING ITEM", "NONE (0 Units | Rs. 0.00)", "#059669")
        self.lbl_lowest = self._make_kpi(kpi_row, "LOWEST SELLING ITEM", "NONE (0 Units)", "#E11D48")
        self.lbl_top_ch = self._make_kpi(kpi_row, "TOP CHANNEL", "MY DIRECT SALES (Rs. 0.00)", "#0284C7")
        content.addLayout(kpi_row)

        # ── Filter Bar ──────────────────────────────────────────────
        fb = QHBoxLayout()
        fb.setSpacing(8)
        today = QDate.currentDate()
        first_of_month = QDate(today.year(), today.month(), 1)

        lbl_from = QLabel("From:")
        lbl_from.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px;")
        self.from_date = self._make_date_edit(first_of_month)

        lbl_to = QLabel("To:")
        lbl_to.setStyleSheet("color: #0F172A; font-weight: 700; font-size: 13px;")
        self.to_date = self._make_date_edit(today)

        self.btn_filter = self._make_btn("Filter", "#0284C7", "#0369A1")
        self.btn_month = self._make_btn("This Month", "#6D28D9", "#5B21B6")
        self.btn_all = self._make_btn("All Dates", "#0D9488", "#0F766E")

        self.btn_filter.clicked.connect(self._apply_custom_filter)
        self.btn_month.clicked.connect(self._apply_this_month)
        self.btn_all.clicked.connect(self._apply_all_dates)

        fb.addWidget(lbl_from)
        fb.addWidget(self.from_date)
        fb.addWidget(lbl_to)
        fb.addWidget(self.to_date)
        fb.addWidget(self.btn_filter)
        fb.addWidget(self.btn_month)
        fb.addWidget(self.btn_all)
        fb.addStretch()
        content.addLayout(fb)

        # ── Charts Split Row (Left: Horizontal Bars | Right: Channel Revenue) ──
        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)

        # Left Chart Card
        left_card = QFrame()
        left_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }")
        lc = QVBoxLayout(left_card)
        lc.setContentsMargins(14, 12, 14, 12)
        lc.setSpacing(8)

        l_title = QLabel("▤ Item Sales Quantities (My Sale vs Route Sale)")
        l_title.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        lc.addWidget(l_title)

        # Legend
        leg = QHBoxLayout()
        leg.setSpacing(14)
        leg.addWidget(self._legend_dot("#0284C7", "My Sale"))
        leg.addWidget(self._legend_dot("#7C3AED", "Route Sale"))
        leg.addStretch()
        lc.addLayout(leg)

        # Dark header strip
        hdr = QFrame()
        hdr.setStyleSheet("background-color: #0F172A; border-radius: 3px; border: none;")
        hdr_l = QHBoxLayout(hdr)
        hdr_l.setContentsMargins(10, 6, 12, 6)
        lbl_hn = QLabel("Item Name")
        lbl_hn.setStyleSheet("color: #FFFFFF; font-weight: 700; font-size: 12px; border: none;")
        lbl_hq = QLabel("Total Qty")
        lbl_hq.setStyleSheet("color: #FFFFFF; font-weight: 700; font-size: 12px; border: none;")
        hdr_l.addWidget(lbl_hn)
        hdr_l.addStretch()
        hdr_l.addWidget(lbl_hq)
        lc.addWidget(hdr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: #FFFFFF; }")
        self.h_chart = HorizontalSalesChart()
        scroll.setWidget(self.h_chart)
        lc.addWidget(scroll, 1)

        # Right Chart Card
        right_card = QFrame()
        right_card.setStyleSheet("QFrame { background-color: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }")
        rc = QVBoxLayout(right_card)
        rc.setContentsMargins(14, 12, 14, 12)
        rc.setSpacing(8)

        r_title = QLabel("▥ Revenue by Sales Channel")
        r_title.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        rc.addWidget(r_title)

        self.v_chart = ChannelRevenueChart()
        rc.addWidget(self.v_chart, 1)

        # Bottom summary cards for My Sale & Route Sale
        sum_row = QHBoxLayout()
        sum_row.setSpacing(8)
        self.lbl_my_rev_box = self._make_mini_box(sum_row, "My Sale", "Rs. 0", "#F0F9FF", "#0284C7", "#BAE6FD")
        self.lbl_route_rev_box = self._make_mini_box(sum_row, "Route Sale", "Rs. 0", "#F5F3FF", "#7C3AED", "#DDD6FE")
        rc.addLayout(sum_row)

        charts_row.addWidget(left_card, 3)
        charts_row.addWidget(right_card, 2)
        content.addLayout(charts_row, 1)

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
        v.setStyleSheet(f"color: {accent}; font-size: 18px; font-weight: 800; border: none;")
        lay.addWidget(t)
        lay.addWidget(v)
        parent.addWidget(card, 1)
        return v

    def _make_mini_box(self, parent, title: str, val: str, bg: str, fg: str, border: str) -> QLabel:
        box = QFrame()
        box.setStyleSheet(f"QFrame {{ background-color: {bg}; border: 1px solid {border}; border-radius: 5px; }}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(2)
        t = QLabel(title)
        t.setAlignment(Qt.AlignCenter)
        t.setStyleSheet("color: #0F172A; font-size: 12px; font-weight: 700; border: none;")
        v = QLabel(val)
        v.setAlignment(Qt.AlignCenter)
        v.setStyleSheet(f"color: {fg}; font-size: 13px; font-weight: 800; border: none;")
        lay.addWidget(t)
        lay.addWidget(v)
        parent.addWidget(box, 1)
        return v

    def _legend_dot(self, color: str, text: str) -> QWidget:
        w = QWidget()
        w.setStyleSheet("border: none;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        dot = QLabel()
        dot.setFixedSize(12, 12)
        dot.setStyleSheet(f"background-color: {color}; border-radius: 2px; border: none;")
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #334155; font-size: 12px; border: none;")
        lay.addWidget(dot)
        lay.addWidget(lbl)
        return w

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
        return de

    def _make_btn(self, text: str, bg: str, hover: str) -> QPushButton:
        b = QPushButton(text)
        b.setCursor(Qt.PointingHandCursor)
        b.setFixedHeight(32)
        b.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg}; color: #FFFFFF; font-weight: 700;
                font-size: 12px; padding: 0 14px; border-radius: 4px; border: none;
            }}
            QPushButton:hover {{ background-color: {hover}; }}
        """)
        return b

    def _apply_custom_filter(self):
        self.use_all_dates = False
        self.refresh_data()

    def _apply_this_month(self):
        self.use_all_dates = False
        qdate = QDate.fromString(self.current_date, "yyyy-MM-dd") if self.current_date else QDate.currentDate()
        self.from_date.setDate(QDate(qdate.year(), qdate.month(), 1))
        self.to_date.setDate(qdate)
        self.refresh_data()

    def _apply_all_dates(self):
        self.use_all_dates = True
        self.refresh_data()

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        qdate = QDate.fromString(sales_date, "yyyy-MM-dd")
        if qdate.isValid() and not self.use_all_dates:
            self.to_date.setDate(qdate)
            self.from_date.setDate(QDate(qdate.year(), qdate.month(), 1))
        self.refresh_data()

    def refresh_data(self):
        if self.use_all_dates:
            rows = self.repo.get_sales_analytics(None, None)
        else:
            from_iso = self.from_date.date().toString("yyyy-MM-dd")
            to_iso = self.to_date.date().toString("yyyy-MM-dd")
            rows = self.repo.get_sales_analytics(from_iso, to_iso)

        total_my_rev = 0.0
        total_route_rev = 0.0
        sold_items = []

        for r in rows:
            my_q = float(r["my_sale_qty"])
            rt_q = float(r["route_sale_qty"])
            tot_q = my_q + rt_q
            price = float(r["selling_price"])
            total_my_rev += my_q * price
            total_route_rev += rt_q * price
            if tot_q > 0:
                sold_items.append((r["name"], tot_q, tot_q * price))

        if sold_items:
            highest = max(sold_items, key=lambda x: x[1])
            lowest = min(sold_items, key=lambda x: x[1])
            self.lbl_highest.setText(f"{highest[0]} ({highest[1]:,.0f} Units | Rs. {highest[2]:,.2f})")
            self.lbl_lowest.setText(f"{lowest[0]} ({lowest[1]:,.0f} Units)")
        else:
            self.lbl_highest.setText("NONE (0 Units | Rs. 0.00)")
            self.lbl_lowest.setText("NONE (0 Units)")

        if total_route_rev > total_my_rev:
            self.lbl_top_ch.setText(f"ROUTE SALES (Rs. {total_route_rev:,.2f})")
        else:
            self.lbl_top_ch.setText(f"MY DIRECT SALES (Rs. {total_my_rev:,.2f})")

        self.h_chart.set_data(rows)
        self.v_chart.set_data(total_my_rev, total_route_rev)
        self.lbl_my_rev_box.setText(f"Rs. {total_my_rev:,.2f}")
        self.lbl_route_rev_box.setText(f"Rs. {total_route_rev:,.2f}")

    def save_data(self):
        pass
