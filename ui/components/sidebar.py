from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Signal, Qt

NAV_SECTIONS = [
    ("OVERVIEW", [
        ("dashboard", "🏠  Dashboard Overview"),
    ]),
    ("INVENTORY & ROUTES", [
        ("page1", "📦  Page 1: Inventory & Stock"),
        ("page2", "📍  Page 2: Location Finance"),
    ]),
    ("SALES & PROFITABILITY", [
        ("page7", "📋  Page 7: My Sale Analytics"),
        ("page7b", "🚚  Page 7B: Route Issue & Return"),
        ("page3", "📊  Page 3: Profit Matrix"),
        ("page8", "📦  Page 8: Combined Sales"),
        ("page9", "📅  Page 9: Cumulative Sales"),
        ("page9b", "📈  Page 9B: Graphical Analytics"),
    ]),
    ("FINANCE & ACCOUNTS", [
        ("page4", "💰  Page 4: Cash, Bank & Bills"),
        ("page5", "🧾  Page 5: Personal Expenses"),
        ("page10", "💳  Page 10: Customer Debtors"),
    ]),
]


class SidebarWidget(QWidget):
    page_selected = Signal(str, str)  # page_key, title

    def __init__(self):
        super().__init__()
        self.setFixedWidth(258)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setObjectName("SidebarRoot")
        self.setStyleSheet("""
            QWidget#SidebarRoot {
                background-color: #0F172A;
                border-right: 1px solid #1E293B;
                font-family: 'Segoe UI';
            }
            QLabel[class="section"] {
                color: #64748B;
                background-color: transparent;
                font-family: 'Segoe UI';
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 0.8px;
                padding: 14px 16px 6px 16px;
            }
            QFrame[class="divider"] {
                background-color: #1E293B;
                border: none;
                max-height: 1px;
                margin: 6px 14px 2px 14px;
            }
            QPushButton {
                text-align: left;
                background-color: transparent;
                color: #CBD5E1;
                font-family: 'Segoe UI';
                font-size: 12.5px;
                font-weight: 500;
                padding: 9px 14px;
                margin: 1px 10px;
                border: none;
                border-radius: 7px;
            }
            QPushButton:hover {
                background-color: #1E293B;
                color: #F8FAFC;
            }
            QPushButton[active="true"] {
                background-color: #2563EB;
                color: #FFFFFF;
                font-weight: 700;
            }
            QPushButton[active="true"]:hover {
                background-color: #1D4ED8;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 12)
        layout.setSpacing(2)

        self.buttons: dict[str, QPushButton] = {}
        for idx, (section_name, items) in enumerate(NAV_SECTIONS):
            if idx > 0:
                div = QFrame()
                div.setProperty("class", "divider")
                div.setFixedHeight(1)
                layout.addWidget(div)

            lbl = QLabel(section_name)
            lbl.setProperty("class", "section")
            layout.addWidget(lbl)

            for key, text in items:
                # Escape '&' as '&&' so Qt renders it literally instead of a shortcut mnemonic
                display_text = text.replace("&", "&&")
                btn = QPushButton(display_text)
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked=False, k=key, t=text: self._on_click(k, t))
                layout.addWidget(btn)
                self.buttons[key] = btn

        layout.addStretch()
        self.set_active("page1")

    def _on_click(self, key: str, title: str):
        self.set_active(key)
        self.page_selected.emit(key, title)

    def set_active(self, active_key: str):
        for key, btn in self.buttons.items():
            btn.setProperty("active", key == active_key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)