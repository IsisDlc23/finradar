import csv
import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from analysis.analysis_result import AnalysisResult
from domain.exceptions import ExportError

logger = logging.getLogger(__name__)


class ResultWriter(ABC):
    def __init__(self, output_dir: str = "exports") -> None:
        self._dir = Path(output_dir)
        self._dir.mkdir(exist_ok=True)

    @abstractmethod
    def write(self, result: AnalysisResult) -> Optional[Path]:
        ...


class CsvWriter(ResultWriter):
    def write(self, result: AnalysisResult) -> Optional[Path]:
        if not result.rows:
            logger.warning("El analisis %s no tiene filas para exportar", result.name)
            return None
        path = self._dir / f"{result.name}.csv"
        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=list(result.rows[0].keys()))
                writer.writeheader()
                writer.writerows(result.rows)
            metrics_path = self._dir / f"{result.name}_metrics.csv"
            with open(metrics_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["metric", "value"])
                for key, value in result.metrics.items():
                    writer.writerow([key, value])
        except OSError as error:
            logger.exception("No se pudo exportar %s", result.name)
            raise ExportError(f"No se pudo exportar {result.name} a CSV") from error
        logger.info("Exportado %s (%d filas)", path, len(result.rows))
        return path


class JsonWriter(ResultWriter):
    def write(self, result: AnalysisResult) -> Optional[Path]:
        if not result.rows:
            logger.warning("El analisis %s no tiene filas para exportar", result.name)
            return None
        path = self._dir / f"{result.name}.json"
        content = {"name": result.name, "metrics": result.metrics, "rows": result.rows}
        try:
            path.write_text(json.dumps(content, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        except OSError as error:
            logger.exception("No se pudo exportar %s", result.name)
            raise ExportError(f"No se pudo exportar {result.name} a JSON") from error
        logger.info("Exportado %s", path)
        return path