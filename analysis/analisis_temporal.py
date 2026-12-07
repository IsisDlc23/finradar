from collections import defaultdict
from typing import List

from analysis.analysis_result import AnalysisResult
from analysis.analysis_strategy import AnalysisStrategy
from domain.transaction import Transaction


class AnalisisTemporal(AnalysisStrategy):

    @property
    def name(self) -> str:
        return "temporal"

    def analyze(self, data: List[Transaction]) -> AnalysisResult:
        groups = {
            "hour": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0}),
            "day": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0}),
            "channel": defaultdict(lambda: {"transactions": 0, "total_amount": 0.0}),
        }

        # Agrupar todas las transacciones
        for transaction in data:

            if transaction.transaction_time:
                hour = transaction.transaction_time[:2]
                groups["hour"][hour]["transactions"] += 1
                groups["hour"][hour]["total_amount"] += transaction.amount

            if transaction.transaction_date:
                day = transaction.transaction_date.strftime("%Y-%m-%d")
                groups["day"][day]["transactions"] += 1
                groups["day"][day]["total_amount"] += transaction.amount

            if transaction.channel:
                channel = transaction.channel
                groups["channel"][channel]["transactions"] += 1
                groups["channel"][channel]["total_amount"] += transaction.amount

        # Construir las filas del resultado
        rows = []

        for group_name, values in groups.items():
            for period, totals in sorted(values.items()):
                transactions = totals["transactions"]
                total_amount = round(totals["total_amount"], 2)
                average_amount = round(total_amount / transactions, 2)

                rows.append({
                    "group_by": group_name,
                    "period": period,
                    "transactions": transactions,
                    "total_amount": total_amount,
                    "average_amount": average_amount,
                })

        # Métricas generales
        metrics = {
            "total_transactions": len(data),
            "hours": len(groups["hour"]),
            "days": len(groups["day"]),
            "channels": len(groups["channel"]),
        }

        return AnalysisResult(
            self.name,
            metrics=metrics,
            rows=rows
        )