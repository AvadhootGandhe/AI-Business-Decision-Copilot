from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from data_loader import BusinessData


@dataclass
class DemandForecastReport:
    forecasts: Dict[int, Dict[str, Any]]
    notes: str


class DemandForecastAgent:
    """
    Uses simple time-series regression per product to estimate
    future demand (units sold) for the next few periods.
    """

    def __init__(self, forecast_horizon: int = 3) -> None:
        self.horizon = forecast_horizon

    def run(self, data: BusinessData) -> DemandForecastReport:
        sales = data.sales.copy()
        # Map months to an ordered numeric index for regression
        month_order = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]
        month_to_idx = {m: i for i, m in enumerate(month_order)}
        sales["month_idx"] = sales["month"].map(month_to_idx).fillna(0).astype(int)

        forecasts: Dict[int, Dict[str, Any]] = {}

        for product_id, group in sales.groupby("product_id"):
            group = (
                group.groupby("month_idx")["units_sold"]
                .sum()
                .reset_index()
                .sort_values("month_idx")
            )
            if group.shape[0] < 2:
                continue

            X = group[["month_idx"]].values
            y = group["units_sold"].values

            model = LinearRegression()
            model.fit(X, y)

            last_idx = int(group["month_idx"].max())
            future_indices = np.arange(last_idx + 1, last_idx + 1 + self.horizon)
            y_pred = model.predict(future_indices.reshape(-1, 1))

            forecasts[int(product_id)] = {
                "historical": group.to_dict(orient="records"),
                "future_indices": future_indices.tolist(),
                "forecast_units": [max(0.0, float(v)) for v in y_pred],
                "slope": float(model.coef_[0]),
            }

        notes = (
            "Per-product linear regression over month index; "
            f"horizon={self.horizon} future periods."
        )

        return DemandForecastReport(forecasts=forecasts, notes=notes)

