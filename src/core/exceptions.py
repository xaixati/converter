
class ConversionError(Exception):
    """Базовое исключение для ошибок конвертации."""
    pass


class UnsupportedFormatError(ConversionError):
    """Формат не поддерживается."""
    def __init__(self, format_name: str) -> None:
        super().__init__(f"Unsupported format: {format_name}")
        self.format_name = format_name


class InvalidBitrateError(ConversionError):
    """Недопустимый битрейт."""
    def __init__(self, bitrate: int) -> None:
        super().__init__(f"Invalid bitrate: {bitrate} kbps")
        self.bitrate = bitrate


class FFmpegExecutionError(ConversionError):
    """Ошибка выполнения ffmpeg."""
    def __init__(self, return_code: int, stderr: str) -> None:
        super().__init__(f"ffmpeg failed with code {return_code}: {stderr}")
        self.return_code = return_code
        self.stderr = stderr


class FileNotFoundError(ConversionError):
    """Файл не найден."""
    def __init__(self, path: str) -> None:
        super().__init__(f"File not found: {path}")
        self.path = path