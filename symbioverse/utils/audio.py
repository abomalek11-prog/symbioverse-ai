from pathlib import Path

from faster_whisper import WhisperModel

from symbioverse.core.config import Settings


class AudioTranscriber:
    """Local speech-to-text helper using faster-whisper."""

    def __init__(self, settings: Settings) -> None:
        self.model = WhisperModel(
            settings.whisper_model_size,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )

    def transcribe_file(self, path: str | Path, language: str = "ar") -> str:
        segments, _info = self.model.transcribe(str(path), language=language)
        return " ".join(segment.text.strip() for segment in segments if segment.text.strip())
