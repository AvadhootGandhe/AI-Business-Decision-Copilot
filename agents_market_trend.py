from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any

import pandas as pd
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from data_loader import BusinessData
from llm_factory import generate_gemini_response


@dataclass
class MarketTrendReport:
    narrative: str
    structured: Dict[str, Any]


class MarketTrendAgent:
    """
    Uses sales history to infer seasonal patterns, demand shifts,
    and under/over-performing products.
    """

    def run(self, data: BusinessData) -> MarketTrendReport:
        sales = data.sales.copy()

        # Aggregate by product and month
        sales_by_month = (
            sales.groupby(["product_id", "month"])["units_sold"]
            .sum()
            .reset_index()
        )

        # Prepare compact CSVs for the LLM
        sales_csv = sales_by_month.head(100).to_csv(index=False)

        template = """
You are a senior retail market analyst.

Given the following aggregated sales by product and month (CSV format):

```csv
{sales_csv}
```

1. Identify products with clear upward demand trends.
2. Identify products with downward or unstable demand.
3. Call out any obvious seasonal patterns (e.g., strong in specific months).
4. For each product, estimate if demand is growing, stable, or declining.

Return your answer as JSON with this structure:
{{
  "high_growth_products": [{{"product_id": 1, "reason": "string"}}],
  "declining_products": [{{"product_id": 1, "reason": "string"}}],
  "seasonal_patterns": ["string"],
  "overall_market_commentary": "string"
}}
"""

        prompt = ChatPromptTemplate.from_template(template)

        # LangChain runnable pipeline: PromptTemplate -> Gemini wrapper
        chain = prompt | RunnableLambda(
            lambda prompt_value: generate_gemini_response(prompt_value.to_string())
        )

        response_text = chain.invoke({"sales_csv": sales_csv})

        try:
            # Try to pull JSON object out of response
            import json
            import re

            text = response_text
            match = re.search(r"\{.*\}", text, re.DOTALL)
            json_text = match.group(0) if match else text
            structured = json.loads(json_text)
        except Exception:
            structured = {
                "high_growth_products": [],
                "declining_products": [],
                "seasonal_patterns": [],
                "overall_market_commentary": str(response_text),
            }

        return MarketTrendReport(
            narrative=structured.get("overall_market_commentary", str(response_text)),
            structured=structured,
        )

