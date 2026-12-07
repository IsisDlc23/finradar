import csv
from pathlib import Path

from analysis.analysis_result import AnalysisResult
from exporters.result_writer import ResultWriter

class CsvWriter(ResultWriter):
    def __init__(self, output_dir="exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def write(self, result: AnalysisResult) -> None:
        file_path = self.output_dir / f"{result.name}.csv"
        
        if not result.rows:
            raise ValueError("No hay resultados para exportar")
        
        fieldnames = list(result.rows[0].keys())
        
        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(result.rows)
        