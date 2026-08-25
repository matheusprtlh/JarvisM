import numpy as np
import sounddevice as sd
import webrtcvad

SAMPLE_RATE = 16000
FRAME_DURATION_MS = 30
FRAME_SIZE = int(SAMPLE_RATE * FRAME_DURATION_MS / 1000)
SILENCE_LIMIT_FRAMES = 8  # 240ms de silêncio antes de parar (confortável pra falar)
MAX_RECORD_SECONDS = 15


class MicRecorder:
    def __init__(self, sample_rate: int = SAMPLE_RATE, vad_aggressiveness: int = 2):
        self.sample_rate = sample_rate
        self._vad = webrtcvad.Vad(vad_aggressiveness)

    def record(self) -> np.ndarray:
        """Grava do microfone ate detectar silencio apos a fala (ou atingir o limite maximo)."""
        frames = []
        silence_count = 0
        speech_started = False
        max_frames = int(MAX_RECORD_SECONDS * 1000 / FRAME_DURATION_MS)

        with sd.InputStream(samplerate=self.sample_rate, channels=1, dtype="int16", blocksize=FRAME_SIZE) as stream:
            for _ in range(max_frames):
                block, _ = stream.read(FRAME_SIZE)
                is_speech = self._vad.is_speech(block.tobytes(), self.sample_rate)
                frames.append(block.copy())

                if is_speech:
                    speech_started = True
                    silence_count = 0
                elif speech_started:
                    silence_count += 1
                    if silence_count >= SILENCE_LIMIT_FRAMES:
                        break

        return np.concatenate(frames, axis=0).flatten()
