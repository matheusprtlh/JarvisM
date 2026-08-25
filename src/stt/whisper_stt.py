import numpy as np
from faster_whisper import WhisperModel

from src.stt.base import SpeechToText


class WhisperSTT(SpeechToText):
    def __init__(self, model_size: str, language: str, device: str = None, compute_type: str = None):
        # Auto-detect GPU se disponível
        if device is None:
            try:
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                device = "cpu"

        # Usar float16 em GPU, int8 em CPU
        if compute_type is None:
            compute_type = "float16" if device == "cuda" else "int8"

        self._model = WhisperModel(model_size, device=device, compute_type=compute_type)
        self._language = language

    def transcribe(self, audio: np.ndarray, sample_rate: int) -> str:
        audio_float = audio.astype(np.float32) / 32768.0
        segments, _ = self._model.transcribe(
            audio_float,
            language=self._language,
            beam_size=1,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        return " ".join(segment.text.strip() for segment in segments).strip()
