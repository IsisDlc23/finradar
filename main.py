import logging
import sys

from domain.exceptions import AppError
from utils.csv_data_loader import CsvDataLoader

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    file_path = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        loader = CsvDataLoader(file_path)
        total = sum(1 for _ in loader.read())
        logger.info("Transacciones leidas: %d", total)
    except AppError as error:
        logger.error("Error de la aplicacion: %s", error)
        sys.exit(1)


if __name__ == "__main__":
    main()