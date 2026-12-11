from abc import ABC, abstractmethod
from typing import Dict, List
from domain.transaction import Transaction


class ITransactionRepository(ABC):
    """Interfaz abstracta para repositorios de transacciones."""

    @abstractmethod
    def save_batch(self, transactions: List[Transaction], batch_size: int = 50_000) -> int:
        """Inserta una lista de transacciones en lotes dentro de MongoDB."""
        pass

    @abstractmethod
    def find_by_filter(self, filters: dict, limit: int = 1_000) -> List[Transaction]:
        """Consulta transacciones aplicando criterios de filtrado."""
        pass

    @abstractmethod
    def count(self, filters: dict = None) -> int:
        """Cuenta el total de transacciones que cumplen el filtro."""
        pass

    @abstractmethod
    def total_amount_by_category(self) -> Dict[str, float]:
        """Obtiene el monto total agrupado por categoría de comercio."""
        pass