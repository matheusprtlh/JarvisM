import pyttsx3

from src.tts.base import TextToSpeech


class PyTTSX3Engine(TextToSpeech):
    def __init__(self, voice: str = None):
        self._engine = pyttsx3.init()
        self._engine.setProperty("rate", 150)
        if voice:
            self._set_voice(voice)

    def _set_voice(self, voice: str) -> None:
        voices = self._engine.getProperty("voices")
        for v in voices:
            if voice.lower() in v.name.lower():
                self._engine.setProperty("voice", v.id)
                return

    def synthesize_to_file(self, text: str, path: str) -> None:
        self._engine.save_to_file(text, path)
        self._engine.runAndWait()
