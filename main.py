from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from agents_data_analyst import DataAnalystAgent
from agents_market_trend import MarketTrendAgent
from agents_demand_forecast import DemandForecastAgent
from agents_strategy import StrategyRecommendationAgent
from agents_report import ReportGeneratorAgent
from data_loader import load_business_data


def run_pipeline(db_path: Optional[str] = None, save_report: bool = True):
    """
    Runs the full multi-agent pipeline:
    1) Load data from SQLite (optionally custom db_path)
    2) Data analysis / cleaning
    3) Market trend analysis (LLM)
    4) Demand forecasting (classical ML)
    5) Strategy recommendations (LLM)
    6) Final report generation
    """
    print("🔄 Loading business data from SQLite...")
    data = load_business_data(db_path=db_path)

    print("🧹 Running Data Analyst Agent...")
    data_agent = DataAnalystAgent()
    data_quality = data_agent.run(data)

    print("📈 Running Market Trend Agent (Gemini)...")
    market_agent = MarketTrendAgent()
    market_trends = market_agent.run(data)

    print("📊 Running Demand Forecast Agent...")
    forecast_agent = DemandForecastAgent(forecast_horizon=3)
    demand_forecast = forecast_agent.run(data)

    print("🧠 Running Strategy Recommendation Agent (Gemini)...")
    strategy_agent = StrategyRecommendationAgent()
    strategy = strategy_agent.run(
        data_quality=data_quality,
        market_trends=market_trends,
        demand_forecast=demand_forecast,
    )

    print("📝 Running Report Generator Agent...")
    report_agent = ReportGeneratorAgent()
    report = report_agent.run(strategy)

    print()
    print(report.text)

    if save_report:
        out_dir = Path("reports")
        out_dir.mkdir(exist_ok=True)
        text_path = out_dir / "business_strategy_report.txt"
        json_path = out_dir / "business_strategy_report.json"

        text_path.write_text(report.text, encoding="utf-8")
        json_path.write_text(json.dumps(report.structured, indent=2), encoding="utf-8")

        print(f"\n💾 Reports saved to: {text_path} and {json_path}")


if __name__ == "__main__":
    run_pipeline()

