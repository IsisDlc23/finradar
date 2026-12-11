from collections import defaultdict
from typing import List

from analysis.analysis_result import AnalysisResult
from analysis.analysis_strategy import AnalysisStrategy
from domain.transaction import Transaction

WEEKDAYS = ["1-Lunes", "2-Martes", "3-Miercoles", "4-Jueves", "5-Viernes", "6-Sabado", "7-Domingo"]


class AnalisisTemporal(AnalysisStrategy):

    @property
    def name(self) -> str:
        return "temporal"

    def analyze(self, data: List[Transaction]) -> AnalysisResult:
        if not data:
            return AnalysisResult(self.name)

        groups = {
            "hour": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0, "frauds": 0}),
            "day": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0, "frauds": 0}),
            "channel": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0, "frauds": 0}),
        }

        for transaction in data:
            keys = {}
            if transaction.transaction_time:
                keys["hour"] = transaction.transaction_time[:2]
            if transaction.transaction_date:
                keys["day"] = WEEKDAYS[transaction.transaction_date.weekday()]
            if transaction.channel:
                keys["channel"] = transaction.channel
            for group_name, key in keys.items():
                totals = groups[group_name][key]
                totals["transactions"] += 1
                totals["total_amount"] += transaction.amount
                totals["frauds"] += transaction.is_fraud

        rows = []
        for group_name, values in groups.items():
            for period, totals in sorted(values.items()):
                transactions = totals["transactions"]
                total_amount = round(totals["total_amount"], 2)
                rows.append({
                    "group_by": group_name,
                    "period": period,
                    "transactions": transactions,
                    "total_amount": total_amount,
                    "average_amount": round(total_amount / transactions, 2),
                    "frauds": totals["frauds"],
                    "fraud_rate_pct": round(totals["frauds"] / transactions * 100, 3),
                })

        metrics = {
            "total_transactions": len(data),
            "hours": len(groups["hour"]),
            "days": len(groups["day"]),
            "channels": len(groups["channel"]),
        }
        return AnalysisResult(self.name, metrics=metrics, rows=rows)