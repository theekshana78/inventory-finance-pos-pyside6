from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QDateEdit, QStackedWidget, QMessageBox, QTableWidget
)
from PySide6.QtCore import QDate
from ui.components.sidebar import SidebarWidget
from ui.pages.dashboard_page import DashboardWidget
from ui.pages.page01_inventory import Page01InventoryWidget
from ui.pages.page02_location import Page02LocationWidget
from ui.pages.page03_profit import Page03ProfitWidget
from ui.pages.page04_reconciliation import Page04ReconciliationWidget
from ui.pages.page05_personal import Page05PersonalWidget
from ui.pages.page07_sales import Page07SalesWidget
from ui.pages.page07b_route import Page07BRouteWidget
from ui.pages.page08_combined import Page08CombinedWidget
from ui.pages.page09_cumulative import Page09CumulativeWidget
from ui.pages.page09b_charts import Page09BChartsWidget
from ui.pages.page10_debtors import Page10DebtorsWidget
from ui.pages.placeholder_page import PlaceholderPage
from database.connection import backup_database
from database.repositories.page01_inventory_repo import Page01InventoryRepo
from database.repositories.page02_location_repo import Page02LocationRepo
from database.repositories.page04_reconciliation_repo import Page04ReconciliationRepo
from database.repositories.page05_personal_repo import Page05PersonalRepo
from database.repositories.page10_debtors_repo import Page10DebtorsRepo
from utils.pdf_exporter import export_pdf_report, extract_table_data


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kumara POS Enterprise — Inventory, Finance & Analytics Workstation")
        self.resize(1360, 780)
        self.inv_repo = Page01InventoryRepo()
        self.loc_repo = Page02LocationRepo()
        self.recon_repo = Page04ReconciliationRepo()
        self.p5_repo = Page05PersonalRepo()
        self.debtors_repo = Page10DebtorsRepo()
        self.active_date = ""

        central = QWidget()
        self.setCentralWidget(central)
        main_vbox = QVBoxLayout(central)
        main_vbox.setContentsMargins(0, 0, 0, 0)
        main_vbox.setSpacing(0)

        # Top Bar
        topbar = QWidget()
        topbar.setFixedHeight(54)
        topbar.setStyleSheet("background-color: #0F172A; color: white;")
        tb = QHBoxLayout(topbar)
        tb.setContentsMargins(10, 6, 10, 6)

        self.btn_menu = QPushButton("☰")
        self.btn_menu.setFixedSize(36, 34)
        self.btn_menu.setStyleSheet("background:#1E293B; color:white; border-radius:4px;")
        self.btn_menu.clicked.connect(self.toggle_sidebar)

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("MM/dd/yyyy")
        self.date_edit.setMinimumWidth(145)
        self.date_edit.setFixedHeight(32)
        self.date_edit.setStyleSheet("""
            QDateEdit {
                background-color: #FFFFFF;
                color: #0F172A;
                padding: 4px 10px;
                border-radius: 4px;
                font-size: 13px;
                font-weight: 600;
            }
            QDateEdit::drop-down {
                width: 24px;
                border: none;
            }
        """)

        # Calendar popup එකේ size එක හා day names හරියට පේන්න
        cal = self.date_edit.calendarWidget()
        cal.setMinimumSize(340, 260)
        cal.setGridVisible(True)
        cal.setVerticalHeaderFormat(cal.VerticalHeaderFormat.NoVerticalHeader)
        cal.setStyleSheet("""
            QCalendarWidget QWidget#qt_calendar_navigationbar {
                background-color: #0F172A;
                color: #FFFFFF;
            }
            QCalendarWidget QToolButton {
                color: #FFFFFF;
                background-color: transparent;
                font-weight: bold;
                font-size: 13px;
                padding: 4px 8px;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #1E293B;
                border-radius: 4px;
            }
            QCalendarWidget QAbstractItemView:enabled {
                background-color: #FFFFFF;
                color: #0F172A;
                selection-background-color: #2563EB;
                selection-color: #FFFFFF;
                font-size: 12px;
            }
            QCalendarWidget QAbstractItemView:disabled {
                color: #94A3B8;
            }
        """)
        self.date_edit.dateChanged.connect(self.on_date_changed)

        self.lbl_badge = QLabel("🏠  DASHBOARD OVERVIEW")
        self.lbl_badge.setStyleSheet(
            "background:#1E293B; color:#38BDF8; font-weight:bold; padding:6px 12px; border-radius:10px;"
        )

        self.btn_save = self._top_btn("Save Data", "#16A34A")
        self.btn_next = self._top_btn("Next Day", "#7C3AED")
        self.btn_backup = self._top_btn("Backup DB", "#0284C7")
        self.btn_pdf = self._top_btn("Export PDF", "#E11D48")
        self.btn_reload = self._top_btn("Reload Project", "#D97706")

        self.btn_save.clicked.connect(self.save_current_page)
        self.btn_next.clicked.connect(self.go_next_day)
        self.btn_backup.clicked.connect(self.do_backup)
        self.btn_pdf.clicked.connect(self.export_current_page_pdf)
        self.btn_reload.clicked.connect(self.reload_current)

        tb.addWidget(self.btn_menu)
        tb.addWidget(QLabel("  SALES DATE:"))
        tb.addWidget(self.date_edit)
        tb.addSpacing(10)
        tb.addWidget(self.lbl_badge)
        tb.addStretch()
        tb.addWidget(self.btn_save)
        tb.addWidget(self.btn_next)
        tb.addWidget(self.btn_backup)
        tb.addWidget(self.btn_pdf)
        tb.addWidget(self.btn_reload)
        main_vbox.addWidget(topbar)

        # Body (Sidebar + Stacked Pages)
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = SidebarWidget()
        self.sidebar.page_selected.connect(self.switch_page)
        body.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.dashboard = DashboardWidget()
        self.dashboard.navigate_requested.connect(self.switch_page)
        self.page1 = Page01InventoryWidget()
        self.page2 = Page02LocationWidget()
        self.page3 = Page03ProfitWidget()
        self.page4 = Page04ReconciliationWidget()
        self.page5 = Page05PersonalWidget()
        self.page7 = Page07SalesWidget()
        self.page7b = Page07BRouteWidget()
        self.page8 = Page08CombinedWidget()
        self.page9 = Page09CumulativeWidget()
        self.page9b = Page09BChartsWidget()
        self.page10 = Page10DebtorsWidget()

        self.pages = {
            "page1": self.page1,
            "dashboard": self.dashboard,
            "page2": self.page2,
            "page7": self.page7,
            "page7b": self.page7b,
            "page3": self.page3,
            "page8": self.page8,
            "page9": self.page9,
            "page9b": self.page9b,
            "page4": self.page4,
            "page5": self.page5,
            "page10": self.page10,
        }
        for widget in self.pages.values():
            self.stack.addWidget(widget)

        body.addWidget(self.stack, 1)
        main_vbox.addLayout(body)

        self.stack.setCurrentWidget(self.dashboard)
        self.sidebar.set_active("dashboard")
        self.active_date = self.current_iso_date()
        self._auto_carry_forward_on_startup(self.active_date)
        self.reload_current()

    def _top_btn(self, text: str, color: str) -> QPushButton:
        b = QPushButton(text)
        b.setStyleSheet(f"background:{color}; color:white; font-weight:bold; padding:7px 12px; border-radius:4px;")
        return b

    def current_iso_date(self) -> str:
        return self.date_edit.date().toString("yyyy-MM-dd")

    def toggle_sidebar(self):
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def switch_page(self, key: str, title: str):
        current = self.stack.currentWidget()
        if current == self.page1:
            self.page1.current_date = self.active_date
            self.page1.save_data(silent=True)
        elif current == self.page2:
            self.page2.current_date = self.active_date
            self.page2.save_data()
        elif current == self.page7:
            self.page7.current_date = self.active_date
            self.page7.save_data()
        elif current == self.page7b:
            self.page7b.current_date = self.active_date
            self.page7b.save_data()
        elif current == self.page3:
            self.page3.save_data()
        elif current == self.page4:
            self.page4.current_date = self.active_date
            self.page4.save_data()
        elif current == self.page5:
            self.page5.current_date = self.active_date
            self.page5.save_data()
        elif current == self.page10:
            self.page10.current_date = self.active_date
            self.page10.save_data()

        target = self.pages[key]
        if key == "dashboard":
            self.dashboard.load_date(self.active_date)
        elif key == "page1":
            self.page1.load_date(self.active_date)
        elif key == "page2":
            self.page2.load_date(self.active_date)
        elif key == "page3":
            self.page3.load_date(self.active_date)
        elif key == "page4":
            self.page4.load_date(self.active_date)
        elif key == "page5":
            self.page5.load_date(self.active_date)
        elif key == "page7":
            self.page7.load_date(self.active_date)
        elif key == "page7b":
            self.page7b.load_date(self.active_date)
        elif key == "page8":
            self.page8.load_date(self.active_date)
        elif key == "page9":
            self.page9.load_date(self.active_date)
        elif key == "page9b":
            self.page9b.load_date(self.active_date)
        elif key == "page10":
            self.page10.load_date(self.active_date)

        self.stack.setCurrentWidget(target)
        self.lbl_badge.setText(title.upper())

    def _auto_carry_forward_on_startup(self, today_iso: str):
        """If today has no saved data yet, carry forward from the most recent previous date."""
        from database.connection import get_connection
        with get_connection() as conn:
            has_today = conn.execute(
                "SELECT 1 FROM daily_inventory WHERE sales_date = ? LIMIT 1", (today_iso,)
            ).fetchone()
            if has_today:
                return
            row = conn.execute(
                "SELECT MAX(sales_date) AS last_date FROM daily_inventory WHERE sales_date < ?",
                (today_iso,)
            ).fetchone()
            last_date = row["last_date"] if row and row["last_date"] else None
        if last_date:
            self.inv_repo.carry_forward_to_next_day(last_date, today_iso)
            self.loc_repo.carry_forward_to_next_day(last_date, today_iso)
            self.recon_repo.carry_forward_to_next_day(last_date, today_iso)
            self.p5_repo.carry_forward_to_next_day(last_date, today_iso)
            self.debtors_repo.carry_forward_to_next_day(last_date, today_iso)

    def _save_all_silently(self):
        if not self.active_date:
            return
        fw = self.focusWidget()
        if fw is not None:
            fw.clearFocus()
        self.page1.current_date = self.active_date
        self.page2.current_date = self.active_date
        self.page4.current_date = self.active_date
        self.page5.current_date = self.active_date
        self.page7.current_date = self.active_date
        self.page7b.current_date = self.active_date
        self.page10.current_date = self.active_date
        self.page1.save_data(silent=True)
        self.page2.save_data()
        self.page3.save_data()
        self.page4.save_data()
        self.page5.save_data()
        self.page7.save_data()
        self.page7b.save_data()
        self.page10.save_data()

    def save_current_page(self):
        self._save_all_silently()
        self.reload_current()
        QMessageBox.information(self, "Saved", f"Data saved for {self.active_date or self.current_iso_date()}.")

    def on_date_changed(self):
        new_date = self.current_iso_date()
        if self.active_date and new_date != self.active_date:
            self._save_all_silently()
        self.active_date = new_date
        self.reload_current()

    def go_next_day(self):
        from_date = self.active_date or self.current_iso_date()
        self._save_all_silently()

        next_qdate = self.date_edit.date().addDays(1)
        to_date = next_qdate.toString("yyyy-MM-dd")
        self.inv_repo.carry_forward_to_next_day(from_date, to_date)
        self.loc_repo.carry_forward_to_next_day(from_date, to_date)
        self.recon_repo.carry_forward_to_next_day(from_date, to_date)
        self.p5_repo.carry_forward_to_next_day(from_date, to_date)
        self.debtors_repo.carry_forward_to_next_day(from_date, to_date)

        self.date_edit.blockSignals(True)
        self.date_edit.setDate(next_qdate)
        self.date_edit.blockSignals(False)

        self.active_date = to_date
        self.reload_current()
        QMessageBox.information(self, "Next Day", f"Saved {from_date} and opened {to_date}.")

    def do_backup(self):
        path = backup_database()
        QMessageBox.information(self, "Backup Complete", f"Database backed up to:\n{path}")

    def export_current_page_pdf(self):
        current_widget = self.stack.currentWidget()
        title = self.lbl_badge.text().strip()
        sales_date = self.active_date or self.current_iso_date()

        # Dashboard එක නම් summary cards + top sales export කරන්න
        if current_widget == self.dashboard:
            d = self.dashboard.repo.get_summary(sales_date)
            summary = [
                ("Total Daily Sale", f"Rs. {d['total_sale']:,.2f}"),
                ("Gross Profit", f"Rs. {d['gross_profit']:,.2f}"),
                ("Cash & Bank", f"Rs. {d['cash_bank']:,.2f}"),
                ("Final Net Balance", f"Rs. {d['final_net']:,.2f}"),
            ]
            headers = ["Item Name", "Units Sold", "Revenue (Rs.)"]
            rows = [
                [it["name"], f"{it['qty']:,.0f}", f"{it['revenue']:,.2f}"]
                for it in d["top_sales"]
            ]
            export_pdf_report(self, "DASHBOARD OVERVIEW", sales_date, summary, headers, rows)
            return

        # අනිත් හැම Page එකකම තියෙන QTableWidget එක auto හොයලා PDF export කරන්න
        tables = current_widget.findChildren(QTableWidget)
        if not tables:
            export_pdf_report(self, title, sales_date, [("Status", "No table data on this page")], [], [])
            return

        headers, rows = extract_table_data(tables[0])
        export_pdf_report(self, title, sales_date, [], headers, rows)

    def reload_current(self):
        iso_date = self.current_iso_date()
        self.active_date = iso_date
        self.dashboard.load_date(iso_date)
        self.page1.load_date(iso_date)
        self.page2.load_date(iso_date)
        self.page3.load_date(iso_date)
        self.page4.load_date(iso_date)
        self.page5.load_date(iso_date)
        self.page7.load_date(iso_date)
        self.page7b.load_date(iso_date)
        self.page8.load_date(iso_date)
        self.page9.load_date(iso_date)
        self.page9b.load_date(iso_date)
        self.page10.load_date(iso_date)

    def closeEvent(self, event):
        self._save_all_silently()
        super().closeEvent(event)