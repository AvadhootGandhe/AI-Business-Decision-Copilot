from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Dict, Optional

import pandas as pd

from config import get_db_path


@dataclass
class BusinessData:
    products: pd.DataFrame
    sales: pd.DataFrame
    inventory: pd.DataFrame

    def to_dict(self) -> Dict[str, str]:
        """
        Convert frames to CSV-like strings for LLM context.
        (Keeps columns but truncates rows for token efficiency.)
        """

        def _frame_to_csv(df: pd.DataFrame, max_rows: int = 50) -> str:
            if df.empty:
                return "EMPTY"
            head = df.head(max_rows)
            return head.to_csv(index=False)

        return {
            "products": _frame_to_csv(self.products),
            "sales": _frame_to_csv(self.sales),
            "inventory": _frame_to_csv(self.inventory),
        }


def load_business_data(db_path: Optional[str] = None) -> BusinessData:
    """
    Load business data from the configured SQLite database.
    If db_path is provided it is used directly, otherwise the value
    from config.get_db_path() is used.
    """
    if db_path is None:
        db_path = get_db_path()

    conn = sqlite3.connect(db_path)
    try:
        products = pd.read_sql_query("SELECT * FROM products", conn)
        sales = pd.read_sql_query("SELECT * FROM sales", conn)
        inventory = pd.read_sql_query("SELECT * FROM inventory", conn)
    finally:
        conn.close()

    return BusinessData(products=products, sales=sales, inventory=inventory)

