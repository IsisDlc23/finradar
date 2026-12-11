import logging
from typing import Dict, List, Optional
from pymongo.errors import PyMongoError

from domain.exceptions import RepositoryError
from domain.transaction import Transaction
from domain.transaction_repository import ITransactionRepository

logger = logging.getLogger(__name__)


class MongoTransactionRepository(ITransactionRepository):

    def __init__(self, database) -> None:
        self._collection = database["transactions"]

    def save_batch(self, transactions: List[Transaction], batch_size: int = 50_000) -> int:
        if not transactions:
            return 0
        try:
            inserted_total = 0
            for i in range(0, len(transactions), batch_size):
                chunk = [
                    tx.to_document() if hasattr(tx, "to_document") else vars(tx)
                    for tx in transactions[i : i + batch_size]
                ]
                result = self._collection.insert_many(chunk, ordered=False)
                inserted_total += len(result.inserted_ids)
            return inserted_total
        except PyMongoError as error:
            logger.exception("Error en save_batch al insertar lote en MongoDB")
            raise RepositoryError("Error al guardar transacciones en lote") from error

    def find_by_filter(
        self, filters: Optional[dict] = None, limit: Optional[int] = None
    ) -> List[Transaction]:
        try:
            cursor = self._collection.find(filters or {}, {"_id": 0})
            if limit is not None:
                cursor = cursor.limit(limit)
            return [Transaction.from_document(doc) for doc in cursor]
        except PyMongoError as error:
            logger.exception("Error en find_by_filter: %s", filters)
            raise RepositoryError("Error al consultar transacciones") from error

    def count(self, filters: Optional[dict] = None) -> int:
        try:
            return self._collection.count_documents(filters or {})
        except PyMongoError as error:
            logger.exception("Error en count")
            raise RepositoryError("Error al contar transacciones") from error

    def total_amount_by_category(self) -> Dict[str, float]:
        pipeline = [
            {"$group": {"_id": "$merchant_category", "total": {"$sum": "$amount"}}},
            {"$sort": {"total": -1}},
        ]
        try:
            return {
                doc["_id"]: round(doc["total"], 2)
                for doc in self._collection.aggregate(pipeline)
            }
        except PyMongoError as error:
            logger.exception("Error en total_amount_by_category")
            raise RepositoryError("Error al agrupar por categoria") from error