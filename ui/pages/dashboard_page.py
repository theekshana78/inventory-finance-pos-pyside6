from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QFrame, QPushButton, QScrollArea
)
from PySide6.QtCore import Qt, Signal
from database.repositories.dashboard_repo import DashboardRepo


class DashboardWidget(QWidget):
    navigate_requested = Signal(str, str)  # (page_key, badge_title)

    def __init__(self):
        super().__init__()
        self.repo = DashboardRepo()
        self.current_date = ""
        self.setStyleSheet("background-color: #F8FAFC; font-family: 'Segoe UI';")
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #F8FAFC; }")
        container = QWidget()
        root = QVBoxLayout(container)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(18)

        # ── Clean Minimal Top Header ────────────────────────────────
        hdr = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_t = QLabel("Overview Dashboard")
        lbl_t.setStyleSheet("color: #0F172A; font-size: 22px; font-weight: 800;")
        lbl_s = QLabel("Kumara POS Enterprise — Live financial, inventory & sales pulse")
        lbl_s.setStyleSheet("color: #64748B; font-size: 13px;")
        title_box.addWidget(lbl_t)
        title_box.addWidget(lbl_s)

        self.lbl_date_pill = QLabel("Today")
        self.lbl_date_pill.setStyleSheet("""
            background-color: #FFFFFF; color: #334155;
            border: 1px solid #CBD5E1; border-radius: 16px;
            padding: 6px 14px; font-size: 12px; font-weight: 700;
        """)
        hdr.addLayout(title_box)
        hdr.addStretch()
        hdr.addWidget(self.lbl_date_pill)
        root.addLayout(hdr)

        # ── 4 Modern Minimal KPI Cards (Left Accent Bar) ────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(14)
        self.kpi_sale = self._make_kpi_card("TOTAL DAILY SALE", "Rs. 0.00", "Direct: Rs. 0 | Route: Rs. 0", "#2563EB", "🛒")
        self.kpi_profit = self._make_kpi_card("TODAY GROSS PROFIT", "Rs. 0.00", "Margin: 0.00% | 0 Units", "#7C3AED", "📈")
        self.kpi_cash = self._make_kpi_card("CASH & BANK LIQUIDITY", "Rs. 0.00", "Stock Value: Rs. 0.00", "#0D9488", "🏦")
        self.kpi_net = self._make_kpi_card("FINAL NET BALANCE", "Rs. 0.00", "Bills: Rs. 0 | Personal: Rs. 0", "#059669", "⚖️")
        for c in (self.kpi_sale, self.kpi_profit, self.kpi_cash, self.kpi_net):
            kpi_row.addWidget(c["frame"], 1)
        root.addLayout(kpi_row)

        # ── Middle 2-Column Panel ───────────────────────────────────
        mid_row = QHBoxLayout()
        mid_row.setSpacing(14)

        # Left: Low Stock Alerts
        self.low_card = QFrame()
        self.low_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; }
        """)
        ll = QVBoxLayout(self.low_card)
        ll.setContentsMargins(16, 14, 16, 14)
        ll.setSpacing(10)

        l_hdr = QHBoxLayout()
        lbl_low_t = QLabel("Low Stock Alerts")
        lbl_low_t.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        self.lbl_low_badge = QLabel("0 Alerts")
        self.lbl_low_badge.setStyleSheet("""
            background-color: #FEE2E2; color: #DC2626;
            border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 700; border: none;
        """)
        l_hdr.addWidget(lbl_low_t)
        l_hdr.addStretch()
        l_hdr.addWidget(self.lbl_low_badge)
        ll.addLayout(l_hdr)

        self.low_list_layout = QVBoxLayout()
        self.low_list_layout.setSpacing(6)
        ll.addLayout(self.low_list_layout)
        ll.addStretch()

        btn_view_inv = QPushButton("Manage Inventory in Page 1 →")
        btn_view_inv.setCursor(Qt.PointingHandCursor)
        btn_view_inv.setStyleSheet("""
            QPushButton {
                background: transparent; color: #2563EB; font-size: 12px;
                font-weight: 700; border: none; text-align: right; padding-top: 4px;
            }
            QPushButton:hover { color: #1D4ED8; }
        """)
        btn_view_inv.clicked.connect(lambda: self.navigate_requested.emit("page1", "PAGE 1: INVENTORY & STOCK CONTROL"))
        ll.addWidget(btn_view_inv)

        # Right: Top Selling Items
        self.top_card = QFrame()
        self.top_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; }
        """)
        tl = QVBoxLayout(self.top_card)
        tl.setContentsMargins(16, 14, 16, 14)
        tl.setSpacing(10)

        t_hdr = QHBoxLayout()
        lbl_top_t = QLabel("Top Selling Items Today")
        lbl_top_t.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        lbl_top_tag = QLabel("By Revenue")
        lbl_top_tag.setStyleSheet("""
            background-color: #EFF6FF; color: #2563EB;
            border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 700; border: none;
        """)
        t_hdr.addWidget(lbl_top_t)
        t_hdr.addStretch()
        t_hdr.addWidget(lbl_top_tag)
        tl.addLayout(t_hdr)

        self.top_list_layout = QVBoxLayout()
        self.top_list_layout.setSpacing(6)
        tl.addLayout(self.top_list_layout)
        tl.addStretch()

        mid_row.addWidget(self.low_card, 1)
        mid_row.addWidget(self.top_card, 1)
        root.addLayout(mid_row)

        # ── Quick Workspace Launcher (Clean 3×3 Grid) ───────────────
        launcher_card = QFrame()
        launcher_card.setStyleSheet("""
            QFrame { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; }
        """)
        lc = QVBoxLayout(launcher_card)
        lc.setContentsMargins(16, 14, 16, 16)
        lc.setSpacing(12)

        l_top = QHBoxLayout()
        lbl_ln = QLabel("Quick Workspace")
        lbl_ln.setStyleSheet("color: #0F172A; font-size: 14px; font-weight: 700; border: none;")
        self.lbl_debt_summary = QLabel("Debtors Remaining: Rs. 0.00  •  Shortage: Rs. 0.00")
        self.lbl_debt_summary.setStyleSheet("color: #B45309; font-size: 12px; font-weight: 700; border: none;")
        l_top.addWidget(lbl_ln)
        l_top.addStretch()
        l_top.addWidget(self.lbl_debt_summary)
        lc.addLayout(l_top)

        grid = QGridLayout()
        grid.setSpacing(10)
        self.launch_btns = {}

        modules = [
            ("page1", "PAGE 1: INVENTORY & STOCK CONTROL", "📦", "Page 1: Inventory & Stock", "#EFF6FF", "#2563EB"),
            ("page2", "PAGE 2: LOCATION FINANCE", "📍", "Page 2: Location Finance", "#ECFDF5", "#059669"),
            ("page3", "PAGE 3: PROFIT & LOSS ANALYTICS", "📊", "Page 3: Profit Matrix", "#F5F3FF", "#7C3AED"),
            ("page4", "PAGE 4: CASH, BANK & BILLS", "💰", "Page 4: Cash, Bank & Bills", "#F0F9FF", "#0284C7"),
            ("page5", "PAGE 5: PERSONAL EXPENSES", "🧾", "Page 5: Personal Expenses", "#FFF1F2", "#E11D48"),
            ("page7", "PAGE 7: MY SALE ANALYTICS", "🛍️", "Page 7: My Sale Analytics", "#ECFDF5", "#0D9488"),
            ("page7b", "PAGE 7B: ROUTE ISSUE & RETURN", "🚚", "Page 7B: Route Issue & Return", "#FFFBEB", "#D97706"),
            ("page8", "PAGE 8: COMBINED SALES ANALYTICS", "📑", "Page 8: Combined Sales", "#EEF2FF", "#4F46E5"),
            ("page10", "PAGE 10: CUSTOMER DEBTORS", "💳", "Page 10: Customer Debtors", "#FFF7ED", "#EA580C"),
        ]
        for idx, (key, badge_title, icon, label, icon_bg, icon_fg) in enumerate(modules):
            btn = self._make_launch_card(key, badge_title, icon, label, icon_bg, icon_fg)
            self.launch_btns[key] = btn
            grid.addWidget(btn["frame"], idx // 3, idx % 3)

        lc.addLayout(grid)
        root.addWidget(launcher_card)
        root.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def _make_kpi_card(self, title: str, value: str, sub: str, accent: str, icon: str) -> dict:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-left: 4px solid {accent};
                border-radius: 10px;
            }}
        """)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)

        top = QHBoxLayout()
        lbl_t = QLabel(title)
        lbl_t.setStyleSheet("color: #64748B; font-size: 11px; font-weight: 700; letter-spacing: 0.4px; border: none;")
        lbl_ic = QLabel(icon)
        lbl_ic.setStyleSheet(f"font-size: 16px; border: none;")
        top.addWidget(lbl_t)
        top.addStretch()
        top.addWidget(lbl_ic)

        lbl_v = QLabel(value)
        lbl_v.setStyleSheet("color: #0F172A; font-size: 22px; font-weight: 800; border: none;")
        lbl_sub = QLabel(sub)
        lbl_sub.setStyleSheet("color: #64748B; font-size: 11px; font-weight: 600; border: none;")

        lay.addLayout(top)
        lay.addWidget(lbl_v)
        lay.addWidget(lbl_sub)
        return {"frame": frame, "value": lbl_v, "sub": lbl_sub}

    def _make_launch_card(self, key: str, badge_title: str, icon: str, title: str, icon_bg: str, icon_fg: str) -> dict:
        frame = QPushButton()
        frame.setCursor(Qt.PointingHandCursor)
        frame.setFixedHeight(64)
        frame.setStyleSheet("""
            QPushButton {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #FFFFFF;
                border: 1px solid #94A3B8;
            }
        """)
        frame.clicked.connect(lambda: self.navigate_requested.emit(key, badge_title))

        lay = QHBoxLayout(frame)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(10)

        ic = QLabel(icon)
        ic.setFixedSize(36, 36)
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet(f"""
            background-color: {icon_bg}; color: {icon_fg};
            border-radius: 8px; font-size: 16px; border: none;
        """)

        txt = QVBoxLayout()
        txt.setSpacing(1)
        lt = QLabel(title)
        lt.setStyleSheet("color: #0F172A; font-size: 13px; font-weight: 700; border: none; background: transparent;")
        ls = QLabel("—")
        ls.setStyleSheet("color: #64748B; font-size: 11px; border: none; background: transparent;")
        txt.addWidget(lt)
        txt.addWidget(ls)

        arrow = QLabel("→")
        arrow.setStyleSheet("color: #94A3B8; font-size: 14px; font-weight: 700; border: none; background: transparent;")

        lay.addWidget(ic)
        lay.addLayout(txt, 1)
        lay.addWidget(arrow)
        return {"frame": frame, "sub": ls}

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def load_date(self, sales_date: str):
        if not sales_date:
            return
        self.current_date = sales_date
        self.lbl_date_pill.setText(f"📅  {sales_date}")
        d = self.repo.get_summary(sales_date)

        # KPI Values
        self.kpi_sale["value"].setText(f"Rs. {d['total_sale']:,.2f}")
        self.kpi_sale["sub"].setText(f"Direct: Rs. {d['direct_sale']:,.0f}  •  Route: Rs. {d['route_sale']:,.0f}")

        self.kpi_profit["value"].setText(f"Rs. {d['gross_profit']:,.2f}")
        self.kpi_profit["sub"].setText(f"Margin: {d['margin_pct']:.2f}%  •  Sold: {d['total_units']:,.0f} Units")

        self.kpi_cash["value"].setText(f"Rs. {d['cash_bank']:,.2f}")
        self.kpi_cash["sub"].setText(f"Stock Value: Rs. {d['stock_val_p1']:,.2f}")

        self.kpi_net["value"].setText(f"Rs. {d['final_net']:,.2f}")
        self.kpi_net["sub"].setText(f"Bills: Rs. {d['total_bills']:,.0f}  •  Personal: Rs. {d['total_personal']:,.0f}")

        # Low Stock Alerts
        self._clear_layout(self.low_list_layout)
        low_list = d["low_stock"]
        self.lbl_low_badge.setText(f"{len(low_list)} Alerts")
        if not low_list:
            ok_lbl = QLabel("All items are sufficiently stocked.")
            ok_lbl.setStyleSheet("color: #059669; font-size: 12px; font-style: italic; border: none;")
            self.low_list_layout.addWidget(ok_lbl)
        else:
            for item in low_list[:5]:
                row = QFrame()
                row.setStyleSheet("""
                    QFrame { background-color: #FFF5F5; border: 1px solid #FECACA; border-radius: 6px; }
                """)
                rl = QHBoxLayout(row)
                rl.setContentsMargins(10, 6, 10, 6)
                nm = QLabel(f"▲  {item['name']}")
                nm.setStyleSheet("color: #1E293B; font-size: 12px; font-weight: 600; border: none; background: transparent;")
                qty = QLabel(f"Final: {item['final_stock']:,.0f}")
                qty.setStyleSheet("color: #DC2626; font-size: 12px; font-weight: 700; border: none; background: transparent;")
                rl.addWidget(nm)
                rl.addStretch()
                rl.addWidget(qty)
                self.low_list_layout.addWidget(row)

        # Top Selling Items
        self._clear_layout(self.top_list_layout)
        top_list = d["top_sales"]
        if not top_list:
            em = QLabel("No sales recorded yet for selected date.")
            em.setStyleSheet("color: #64748B; font-size: 12px; font-style: italic; border: none;")
            self.top_list_layout.addWidget(em)
        else:
            for i, item in enumerate(top_list, start=1):
                row = QFrame()
                row.setStyleSheet("""
                    QFrame { background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; }
                """)
                rl = QHBoxLayout(row)
                rl.setContentsMargins(10, 6, 10, 6)
                nm = QLabel(f"#{i}   {item['name']}")
                nm.setStyleSheet("color: #0F172A; font-size: 12px; font-weight: 600; border: none; background: transparent;")
                val = QLabel(f"{item['qty']:,.0f} units  •  Rs. {item['revenue']:,.2f}")
                val.setStyleSheet("color: #2563EB; font-size: 12px; font-weight: 700; border: none; background: transparent;")
                rl.addWidget(nm)
                rl.addStretch()
                rl.addWidget(val)
                self.top_list_layout.addWidget(row)

        # Debtors summary + Launcher subtitles
        self.lbl_debt_summary.setText(
            f"Debtors Remaining: Rs. {d['debtors_remaining']:,.2f}  •  Shortage: Rs. {d['debtors_shortage']:,.2f}"
        )
        self.launch_btns["page1"]["sub"].setText(f"{d['total_items']} Items  •  {len(low_list)} Low Stock")
        self.launch_btns["page2"]["sub"].setText(f"Net: Rs. {d['loc_val_p2']:,.2f}")
        self.launch_btns["page3"]["sub"].setText(f"Margin: {d['margin_pct']:.2f}%  •  Profit: Rs. {d['gross_profit']:,.0f}")
        self.launch_btns["page4"]["sub"].setText(f"{d['bills_count']} Bills  •  Rs. {d['total_bills']:,.2f}")
        self.launch_btns["page5"]["sub"].setText(f"{d['personal_count']} Entries  •  Rs. {d['total_personal']:,.2f}")
        self.launch_btns["page7"]["sub"].setText(f"{d['direct_units']:,.0f} Units  •  Rs. {d['direct_sale']:,.2f}")
        self.launch_btns["page7b"]["sub"].setText(f"{d['route_units']:,.0f} Units  •  Rs. {d['route_sale']:,.2f}")
        self.launch_btns["page8"]["sub"].setText(f"{d['total_units']:,.0f} Combined Units Sold")
        self.launch_btns["page10"]["sub"].setText(f"{d['debtors_count']} Debtors  •  Due: Rs. {d['debtors_due']:,.2f}")

    def save_data(self):
        pass
