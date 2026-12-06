import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Generator

from domain.exceptions import DataLoadError

logger = logging.getLogger(__name__)


class CsvDataLoader:
    def __init__(self, file_path=None) -> None:
        if file_path is None:
            self._file_path = Path(__file__).parent.parent / "data" / "transactions.csv"
        else:
            self._file_path = Path(file_path)

    def read(self) -> Generator[Dict[str, Any], None, None]:
        try:
            with open(self._file_path, mode="r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row_number, row in enumerate(reader, start=2):
                    try:
                        row["amount"] = float(row["amount"])
                        row["transaction_date"] = datetime.fromisoformat(row["transaction_date"]).date()
                        row["is_fraud"] = int(row["is_fraud"])
                        row["is_international"] = int(row["is_international"])
                        yield row
                    except (ValueError, KeyError) as error:
                        logger.warning("Error de formato en la fila %d: %s", row_number, error)
        except FileNotFoundError as error:
            logger.error("No se encontro el archivo en la ruta: %s", self._file_path)
            raise DataLoadError(f"No se encontro el archivo: {self._file_path}") from error