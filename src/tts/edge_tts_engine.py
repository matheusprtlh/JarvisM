import asyncio
import threading

import edge_tts

from src.tts.base import TextToSpeech


class EdgeTTSEngine(TextToSpeech):
    def __init__(self, voice: str):
        self._voice = voice
        self._loop = None
        self._thread = None
        self._start_event_loop()

    def _start_event_loop(self) -> None:
        def run_loop():
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self._loop.run_forever()

        self._thread = threading.Thread(target=run_loop, daemon=True)
        self._thread.start()

        import time
        time.sleep(0.1)

    def synthesize_to_file(self, text: str, path: str) -> None:
        future = asyncio.run_coroutine_threadsafe(self._synthesize(text, path), self._loop)
        future.result(timeout=30)

    async def _synthesize(self, text: str, path: str) -> None:
        communicate = edge_tts.Communicate(text, self._voice, rate="+20%")
        await communicate.save(path)
