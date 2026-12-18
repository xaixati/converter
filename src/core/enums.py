from enum import Enum


class AudioFormat(str, Enum):
    """Поддерживаемые аудиоформаты."""
    MP3 = "mp3"
    OGG = "ogg"

    @property
    def codec(self) -> str:
        return {
            AudioFormat.MP3: "libmp3lame",
            AudioFormat.OGG: "libvorbis",
        }[self]

    @property
    def extension(self) -> str:
        return self.value


class Bitrate:
    """Битрейт аудио (kbps).

    Математическая база:
    Битрейт R (бит/с) — это скалярная величина, не обязательно из конечного множества.
    Для VBR (Variable Bitrate) файлов битрейт может быть любым положительным числом.

    Этот класс:
    - Принимает любое положительное целое число (гибкость)
    - Имеет предопределённые константы для стандартных значений (удобство)
    - Сохраняет типобезопасность (не просто int)
    """

    # Предопределённые константы (стандартные битрейты)
    K64 = None
    K96 = None
    K128 = None
    K192 = None
    K256 = None
    K320 = None

    # Допустимые диапазоны
    # MP3: стандарт MPEG-1 Layer III (32-320 kbps)
    # OGG Vorbis: зависит от числа каналов
    MIN_MP3_KBPS = 32
    MAX_MP3_KBPS = 320
    MIN_OGG_MONO_KBPS = 32
    MAX_OGG_MONO_KBPS = 240
    MIN_OGG_STEREO_KBPS = 45
    MAX_OGG_STEREO_KBPS = 500

    def __init__(self, kbps: int) -> None:
        """Инициализация битрейта.

        Args:
            kbps: Битрейт в килобитах в секунду.

        Raises:
            ValueError: Если kbps <= 0.
        """
        if kbps <= 0:
            raise ValueError(f"Bitrate must be positive, got {kbps}")
        self._kbps = kbps

    @property
    def value(self) -> int:
        """Битрейт в kbps."""
        return self._kbps

    @property
    def bps(self) -> int:
        """Битрейт в bps (бит в секунду)."""
        return self._kbps * 1000

    def get_valid_range(self, fmt: "AudioFormat", channels: "Channels") -> tuple[int, int]:
        """Возвращает допустимый диапазон битрейта для данного формата и каналов.

        Returns:
            (min_kbps, max_kbps) — замкнутый интервал допустимых значений.
        """
        if fmt == AudioFormat.MP3:
            return (self.MIN_MP3_KBPS, self.MAX_MP3_KBPS)
        elif fmt == AudioFormat.OGG:
            if channels == Channels.MONO:
                return (self.MIN_OGG_MONO_KBPS, self.MAX_OGG_MONO_KBPS)
            else:  # STEREO
                return (self.MIN_OGG_STEREO_KBPS, self.MAX_OGG_STEREO_KBPS)
        return (0, 9999)  # fallback

    def clamp(self, fmt: "AudioFormat", channels: "Channels") -> "Bitrate":
        """Клампинг битрейта к допустимому диапазону.

        Математически: проекция на замкнутый интервал [min, max].
        clamp(x) = max(min, min(max, x))
        """
        min_kbps, max_kbps = self.get_valid_range(fmt, channels)
        clamped = max(min_kbps, min(max_kbps, self._kbps))
        return Bitrate(clamped)

    def is_valid(self, fmt: "AudioFormat", channels: "Channels") -> bool:
        """Проверяет, находится ли битрейт в допустимом диапазоне."""
        min_kbps, max_kbps = self.get_valid_range(fmt, channels)
        return min_kbps <= self._kbps <= max_kbps

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Bitrate):
            return self._kbps == other._kbps
        if isinstance(other, int):
            return self._kbps == other
        return False

    def __hash__(self) -> int:
        return hash(self._kbps)

    def __repr__(self) -> str:
        return f"Bitrate({self._kbps})"

    def __str__(self) -> str:
        return f"{self._kbps} kbps"


# Инициализация предопределённых констант
Bitrate.K64 = Bitrate(64)
Bitrate.K96 = Bitrate(96)
Bitrate.K128 = Bitrate(128)
Bitrate.K192 = Bitrate(192)
Bitrate.K256 = Bitrate(256)
Bitrate.K320 = Bitrate(320)

class Channels(int, Enum):
    """Количество аудиоканалов."""
    MONO = 1
    STEREO = 2

    @property
    def ffmpeg_value(self) -> int:
        return self.value