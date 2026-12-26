# Kumara POS Enterprise

A modern desktop POS, Inventory, Finance & Analytics workstation built with **Python**, **PySide6**, and **SQLite**. Designed for daily business operations including stock control, direct and route sales tracking, profit analysis, cash/bank reconciliation, personal expense management, and customer debtor tracking.

---

## Features

- **Overview Dashboard:** Clean, real-time executive summary with KPI cards (Total Daily Sale, Gross Profit, Cash & Bank Liquidity, Final Net Balance), Low Stock Alerts, Top Selling Items, and a 3×3 Quick Workspace launcher.
- **Inventory & Stock Control (Page 1):** Track routine stock, new stock, pricing, and final balances with automatic low-stock detection.
- **Location Finance (Page 2):** Manage location-based financial allocations and daily balances.
- **Profit Matrix (Page 3):** Item-level cost, selling price, gross profit, and margin percentage analytics.
- **Cash, Bank & Bills (Page 4):** Reconcile cash in hand, bank balances, and business bills against total stock and location values.
- **Personal Expenses (Page 5):** Record personal daily cash withdrawals and non-business expenses with live net balance impact.
- **Direct & Route Sales (Pages 7 & 7B):** Separate tracking for direct sales (`My Sale Analytics`) and route issue/return operations.
- **Combined & Cumulative Sales (Pages 8 & 9):** Consolidated daily sales and historical cumulative performance reports.
- **Graphical Analytics (Page 9B):** Visual charts for quick sales and profit insights.
- **Customer Debtors (Page 10):** Track customer credit, daily payments, remaining balances, and shortage/arrears.
- **Automatic Day Carry-Forward:** Seamless transition to the next business day while carrying forward inventory, finances, expenses, and debtor records.
- **Built-in Database Backup:** Automatic backup on exit plus one-click manual backup from the top bar.

---

## Tech Stack

- **Language:** Python 3.x
- **GUI Framework:** PySide6 (Qt for Python)
- **Database:** SQLite3 (auto-initialized on first launch)
- **Packaging:** PyInstaller (standalone Windows `.exe`)

---

## Getting Started (Development)

### 1. Clone the Repository
```bash
git clone [https://github.com/YOUR_USERNAME/kumara-pos-enterprise.git](https://github.com/YOUR_USERNAME/kumara-pos-enterprise.git)
cd kumara-pos-enterprise
