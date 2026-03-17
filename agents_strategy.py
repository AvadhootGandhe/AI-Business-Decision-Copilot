from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from agents_demand_forecast import DemandForecastReport
from agents_market_trend import MarketTrendReport
from agents_data_analyst import DataQualityReport
from llm_factory import generate_gemini_response


@dataclass
class StrategyRecommendationReport:
    narrative: str
    structured: Dict[str, Any]


class StrategyRecommendationAgent:
    """
    Combines data quality metrics, market trends, and demand forecasts
    into concrete business actions: pricing, inventory, and marketing.
    """

    def run(
        self,
        data_quality: DataQualityReport,
        market_trends: MarketTrendReport,
        demand_forecast: DemandForecastReport,
    ) -> StrategyRecommendationReport:
        prompt_template = """
You are an AI business strategist for a retail company.

You are given:

1) Data quality and product metrics (JSON):
```json
{data_quality_json}
```

2) Market trend analysis (JSON):
```json
{market_trends_json}
```

3) Demand forecast per product (JSON):
```json
{demand_forecast_json}
```

Using this information, produce:

- Inventory recommendations (what to restock, where risk of stockout exists, and suggested reorder points).
- Pricing recommendations (which products could bear higher prices, which may need discounts).
- Marketing campaign suggestions (which products, when to promote, and suggested messaging focus).

Return your answer strictly as JSON with this structure:
{{
  "inventory_recommendations": [
    {{"product_id": 1, "action": "string", "reason": "string"}}
  ],
  "pricing_recommendations": [
    {{"product_id": 1, "action": "string", "reason": "string"}}
  ],
  "marketing_recommendations": [
    {{"product_id": 1, "campaign_idea": "string", "timing": "string", "reason": "string"}}
  ],
  "executive_summary": "string"
}}
"""
        import json

        dq_json = json.dumps(data_quality.summary, default=str)
        mt_json = json.dumps(market_trends.structured, default=str)
        df_json = json.dumps(demand_forecast.forecasts, default=str)

        prompt = ChatPromptTemplate.from_template(prompt_template)

        chain = prompt | RunnableLambda(
            lambda prompt_value: generate_gemini_response(prompt_value.to_string())
        )

        response_text = chain.invoke(
            {
                "data_quality_json": dq_json,
                "market_trends_json": mt_json,
                "demand_forecast_json": df_json,
            }
        )

        try:
            import re

            text = response_text
            match = re.search(r"\{.*\}", text, re.DOTALL)
            json_text = match.group(0) if match else text
            structured = json.loads(json_text)
        except Exception:
            structured = {
                "inventory_recommendations": [],
                "pricing_recommendations": [],
                "marketing_recommendations": [],
                "executive_summary": str(response_text),
            }

        return StrategyRecommendationReport(
            narrative=structured.get("executive_summary", str(response_text)),
            structured=structured,
        )

