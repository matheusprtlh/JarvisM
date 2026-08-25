import time
import numpy as np
import sounddevice as sd
from openwakeword import utils
from openwakeword.model import Model

SAMPLE_RATE = 16000
CHUNK_SIZE = 1280


class WakeWordDetector:
    def __init__(self, wakeword: str = "hey_jarvis", threshold: float = 0.5):
        utils.download_models([wakeword])
        self._model = Model(wakeword_models=[wakeword], inference_framework="onnx")
        self._wakeword = wakeword
        self._threshold = threshold

    def wait_for_wakeword(self) -> None:
        """Bloqueia escutando o microfone ate detectar a wake word."""
        self._model.reset()
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=CHUNK_SIZE, latency="low") as stream:
            while True:
                chunk, _ = stream.read(CHUNK_SIZE)
                scores = self._model.predict(chunk.flatten())
                if scores[self._wakeword] >= self._threshold:
                    return
