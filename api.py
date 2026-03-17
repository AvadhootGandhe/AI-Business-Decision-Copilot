from __future__ import annotations

from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents_data_analyst import DataAnalystAgent
from agents_market_trend import MarketTrendAgent
from agents_demand_forecast import DemandForecastAgent
from agents_strategy import StrategyRecommendationAgent
from agents_report import ReportGeneratorAgent
from data_loader import load_business_data


app = FastAPI(title="AI Business Decision Copilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    db_name: str


class AnalyzeResponse(BaseModel):
    db_name: str
    report_text: str
    report_structured: dict


@app.get("/databases", response_model=List[str])
def list_databases() -> List[str]:
    """
    List all .db files under the local ./data directory.
    """
    data_dir = Path(__file__).parent / "data"
    if not data_dir.exists():
        return []

    return sorted([p.name for p in data_dir.glob("*.db")])


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_database(payload: AnalyzeRequest) -> AnalyzeResponse:
    """
    Run the full multi-agent analysis pipeline for a selected database.
    The db is expected in ./data/<db_name>.
    """
    data_dir = Path(__file__).parent / "data"
    db_path = data_dir / payload.db_name

    if not db_path.exists():
        raise HTTPException(status_code=404, detail="Database not found")

    business_data = load_business_data(db_path=str(db_path))

    data_agent = DataAnalystAgent()
    data_quality = data_agent.run(business_data)

    market_agent = MarketTrendAgent()
    market_trends = market_agent.run(business_data)

    forecast_agent = DemandForecastAgent(forecast_horizon=3)
    demand_forecast = forecast_agent.run(business_data)

    strategy_agent = StrategyRecommendationAgent()
    strategy = strategy_agent.run(
        data_quality=data_quality,
        market_trends=market_trends,
        demand_forecast=demand_forecast,
    )

    report_agent = ReportGeneratorAgent()
    report = report_agent.run(strategy)

    return AnalyzeResponse(
        db_name=payload.db_name,
        report_text=report.text,
        report_structured=report.structured,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

