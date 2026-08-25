from abc import ABC, abstractmethod

import numpy as np


class SpeechToText(ABC):
    @abstractmethod
    def transcribe(self, audio: np.ndarray, sample_rate: int) -> str:
        """Recebe audio PCM int16 mono e retorna o texto transcrito."""
        raise NotImplementedError
