from pathlib import Path
from typing import Protocol, runtime_checkable

from .dto import AudioSpec, ConversionParams, ConversionResult


@runtime_checkable
class AudioConverter(Protocol):
    """Интерфейс (контракт) аудио-конвертера.
    - probe: Path → AudioSpec (чистая функция, идемпотентна)
    - convert: ConversionParams → ConversionResult (функция с side effect)

    Этот Protocol позволяет бизнес-логике зависеть от абстракции,
    а не от конкретной реализации (FFmpeg, GStreamer, Fake для тестов).
    """

    def probe(self, file_path: Path) -> AudioSpec:
        """Получить метаданные аудиофайла без его изменения.

        Raises:
            ValueError / ConversionError: Если файл не является аудио или повреждён.
        """
        ...

    def convert(self, params: ConversionParams) -> ConversionResult:
        """Конвертировать аудиофайл согласно параметрам.

        Raises:
            ConversionError: Если процесс конвертации завершился с ошибкой.
        """
        ...