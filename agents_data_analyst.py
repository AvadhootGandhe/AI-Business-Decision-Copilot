from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any

import numpy as np
import pandas as pd

from data_loader import BusinessData


@dataclass
class DataQualityReport:
    summary: Dict[str, Any]
    notes: str


class DataAnalystAgent:
    """
    Cleans and summarizes the raw business data.
    """

    def run(self, data: BusinessData) -> DataQualityReport:
        products = data.products.copy()
        sales = data.sales.copy()
        inventory = data.inventory.copy()

        # Basic cleaning – drop fully empty rows and standardize column names
        for df in (products, sales, inventory):
            df.dropna(how="all", inplace=True)
            df.columns = [c.strip().lower() for c in df.columns]

        # Handle missing numeric data with simple imputations
        numeric_cols_sales = sales.select_dtypes(include=[np.number]).columns
        sales[numeric_cols_sales] = sales[numeric_cols_sales].fillna(
            sales[numeric_cols_sales].median()
        )

        numeric_cols_inventory = inventory.select_dtypes(include=[np.number]).columns
        inventory[numeric_cols_inventory] = inventory[numeric_cols_inventory].fillna(
            inventory[numeric_cols_inventory].median()
        )

        # Simple feature engineering
        if "units_sold" in sales.columns and "revenue" in sales.columns:
            sales["avg_selling_price"] = sales["revenue"] / sales["units_sold"].replace(
                0, np.nan
            )

        # Aggregate metrics
        sales_by_product = (
            sales.groupby("product_id")["units_sold"]
            .sum()
            .reset_index()
            .rename(columns={"units_sold": "total_units_sold"})
        )

        revenue_by_product = (
            sales.groupby("product_id")["revenue"]
            .sum()
            .reset_index()
            .rename(columns={"revenue": "total_revenue"})
        )

        # Merge metrics into a single frame
        metrics = products.merge(sales_by_product, on="product_id", how="left").merge(
            revenue_by_product, on="product_id", how="left"
        )

        # Inventory join
        metrics = metrics.merge(inventory, on="product_id", how="left")

        summary = {
            "row_counts": {
                "products": int(products.shape[0]),
                "sales": int(sales.shape[0]),
                "inventory": int(inventory.shape[0]),
            },
            "missing_values": {
                "products": products.isna().sum().to_dict(),
                "sales": sales.isna().sum().to_dict(),
                "inventory": inventory.isna().sum().to_dict(),
            },
            "product_metrics": metrics.to_dict(orient="records"),
        }

        notes = (
            "Data cleaned with median imputation for numeric columns and "
            "basic sales / inventory metrics computed per product."
        )

        return DataQualityReport(summary=summary, notes=notes)

