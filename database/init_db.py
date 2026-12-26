from database.connection import get_connection
from database.schemas.items_schema import create_items_table
from database.schemas.page01_inventory_schema import create_page01_tables
from database.schemas.page02_location_schema import create_page02_tables
from database.schemas.page03_profit_schema import create_page03_tables
from database.schemas.page04_reconciliation_schema import create_page04_tables
from database.schemas.page05_personal_schema import create_page05_tables
from database.schemas.page07_sales_schema import create_page07_tables
from database.schemas.page07b_route_schema import create_page07b_tables
from database.schemas.page10_debtors_schema import create_page10_tables


def initialize_database() -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        create_items_table(cursor)
        create_page01_tables(cursor)
        create_page02_tables(cursor)
        create_page03_tables(cursor)
        create_page04_tables(cursor)
        create_page05_tables(cursor)
        create_page07_tables(cursor)
        create_page07b_tables(cursor)
        create_page10_tables(cursor)
        conn.commit()