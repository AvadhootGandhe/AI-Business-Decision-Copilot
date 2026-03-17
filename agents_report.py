from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any

from tabulate import tabulate

from agents_strategy import StrategyRecommendationReport


@dataclass
class BusinessInsightReport:
    """
    Final human-readable report string plus structured data for UI / API use.
    """

    text: str
    structured: Dict[str, Any]


class ReportGeneratorAgent:
    """
    Converts the strategy agent's JSON into a concise, readable report.
    """

    def run(self, strategy: StrategyRecommendationReport) -> BusinessInsightReport:
        s = strategy.structured

        inv = s.get("inventory_recommendations", [])
        pricing = s.get("pricing_recommendations", [])
        mkt = s.get("marketing_recommendations", [])
        summary = s.get("executive_summary", strategy.narrative)

        lines = []
        lines.append("AI Business Strategy Report")
        lines.append("=" * 32)
        lines.append("")
        lines.append("Executive Summary")
        lines.append("-" * 18)
        lines.append(summary)
        lines.append("")

        if inv:
            lines.append("Inventory Recommendations")
            lines.append("-" * 26)
            inv_table = tabulate(
                [
                    [r.get("product_id"), r.get("action"), r.get("reason")]
                    for r in inv
                ],
                headers=["Product ID", "Action", "Reason"],
                tablefmt="github",
            )
            lines.append(inv_table)
            lines.append("")

        if pricing:
            lines.append("Pricing Recommendations")
            lines.append("-" * 25)
            pricing_table = tabulate(
                [
                    [r.get("product_id"), r.get("action"), r.get("reason")]
                    for r in pricing
                ],
                headers=["Product ID", "Action", "Reason"],
                tablefmt="github",
            )
            lines.append(pricing_table)
            lines.append("")

        if mkt:
            lines.append("Marketing Recommendations")
            lines.append("-" * 27)
            mkt_table = tabulate(
                [
                    [
                        r.get("product_id"),
                        r.get("campaign_idea"),
                        r.get("timing"),
                        r.get("reason"),
                    ]
                    for r in mkt
                ],
                headers=["Product ID", "Campaign", "Timing", "Reason"],
                tablefmt="github",
            )
            lines.append(mkt_table)
            lines.append("")

        text = "\n".join(lines)

        return BusinessInsightReport(text=text, structured=s)

