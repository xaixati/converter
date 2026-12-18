"""
Application Layer Ports (Interfaces).

Определяет контракты для внешних зависимостей (Repository).
Реализации живут в Infrastructure Layer.
"""
from pathlib import Path
from typing import Protocol, runtime_checkable


@runtime_checkable
class ConversionRepository(Protocol):
    """
    Порт для работы с историей конвертаций Реализация: src/infrastructure/repositories.py (DjangoConversionRepository)
    """

    def get_by_id(self, record_id: int) -> object:

        ...

    def mark_success(self, record_id: int, output_filename: str) -> None:

        ...

    def mark_failed(self, record_id: int, error_message: str) -> None:

        ...

    def get_statistics(self) -> dict[str, int]:

        ...