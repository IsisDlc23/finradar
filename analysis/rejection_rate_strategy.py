from collections import defaultdict
from typing import List

from analysis.analysis_result import AnalysisResult
from analysis.analysis_strategy import AnalysisStrategy
from domain.transaction import Transaction

STATUS_FIELDS = {"Aprobada": "approved", "Rechazada": "rejected", "Reversada": "reversed"}


def _new_totals() -> dict:
    return {"transactions": 0, "approved": 0, "rejected": 0, "reversed": 0, "amount": 0.0}


def _rate(part: int, total: int) -> float:
    return round(part / total * 100, 2) if total else 0.0


class RejectionRateStrategy(AnalysisStrategy):
    @property
    def name(self) -> str:
        return "rates"

    def analyze(self, data: List[Transaction]) -> AnalysisResult:
        if not data:
            return AnalysisResult(self.name)

        groups = {"channel": defaultdict(_new_totals), "category": defaultdict(_new_totals)}
        overall = _new_totals()

        for transaction in data:
            field = STATUS_FIELDS.get(transaction.status)
            targets = [
                groups["channel"][transaction.channel],
                groups["category"][transaction.merchant_category],
                overall,
            ]
            for totals in targets:
                totals["transactions"] += 1
                totals["amount"] += transaction.amount
                if field:
                    totals[field] += 1

        rows = []
        for group_name, values in groups.items():
            for key, totals in sorted(values.items()):
                count = totals["transactions"]
                rows.append({
                    "group_by": group_name,
                    "value": key,
                    "transactions": count,
                    "approval_rate_pct": _rate(totals["approved"], count),
                    "rejection_rate_pct": _rate(totals["rejected"], count),
                    "reversal_rate_pct": _rate(totals["reversed"], count),
                    "average_ticket": round(totals["amount"] / count, 2),
                })

        channels = [row for row in rows if row["group_by"] == "channel"]
        worst = max(channels, key=lambda row: row["rejection_rate_pct"])
        metrics = {
            "total_transactions": overall["transactions"],
            "approval_rate_pct": _rate(overall["approved"], overall["transactions"]),
            "rejection_rate_pct": _rate(overall["rejected"], overall["transactions"]),
            "reversal_rate_pct": _rate(overall["reversed"], overall["transactions"]),
            "average_ticket": round(overall["amount"] / overall["transactions"], 2),
            "highest_rejection_channel": worst["value"],
        }
        return AnalysisResult(self.name, metrics=metrics, rows=rows)