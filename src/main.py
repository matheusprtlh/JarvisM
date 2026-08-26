import os
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
except AttributeError:
    pass

import keyboard
from google.genai import errors as genai_errors

from src import config
from src.assistant.jarvis import Jarvis
from src.assistant.tools.registry import ToolRegistry
from src.assistant.tools.app_tool import OpenAppTool, CloseAppTool
from src.assistant.tools.url_tool import OpenURLTool
from src.assistant.tools.screenshot_tool import ScreenshotTool
from src.audio.player import AudioPlayer
from src.audio.recorder import MicRecorder
from src.gui.webview_window import WebChatWindow
from src.llm.gemini_provider import GeminiProvider
from src.memory.session_memory import SessionMemory
from src.stt.whisper_stt import WhisperSTT
from src.tts.edge_tts_engine import EdgeTTSEngine
from src.wakeword.detector import WakeWordDetector

EXIT_COMMANDS = {"sair", "exit", "quit", "finalizar"}


def speak(tts: EdgeTTSEngine, player: AudioPlayer, text: str) -> None:
    def _play_async() -> None:
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        try:
            tts.synthesize_to_file(text, path)
            player.play(path)
        finally:
            os.remove(path)

    threading.Thread(target=_play_async, daemon=True).start()


def main() -> None:
    llm = GeminiProvider(
        api_key=config.GEMINI_API_KEY,
        model=config.GEMINI_MODEL,
        system_instruction=config.JARVIS_SYSTEM_PROMPT,
    )
    memory = SessionMemory()
    tools = ToolRegistry()
    tools.register(OpenAppTool())
    tools.register(CloseAppTool())
    tools.register(OpenURLTool())
    tools.register(ScreenshotTool())
    jarvis = Jarvis(llm_provider=llm, memory=memory, tool_registry=tools)

    recorder = MicRecorder(vad_aggressiveness=3)
    tts = EdgeTTSEngine(voice=config.TTS_VOICE)
    player = AudioPlayer()
    stt: WhisperSTT | None = None
    session_ended = threading.Event()
    f9_lock = threading.Lock()
    window_ref = None

    # Cache de respostas frequentes (instantâneas, sem LLM)
    jarvis.set_cached_response("qual é o seu nome", "Meu nome é Jarvis, seu assistente de voz pessoal.")
    jarvis.set_cached_response("oi", "Oi! Como posso te ajudar?")
    jarvis.set_cached_response("olá", "Olá! Como posso te ajudar?")

    def handle_speak(window: WebChatWindow) -> None:
        window.set_active(True)
        window.set_status("Ouvindo...")
        t_record_start = time.perf_counter()
        audio = recorder.record()
        t_record_end = time.perf_counter()

        window.set_status("Transcrevendo...")
        user_text = stt.transcribe(audio, recorder.sample_rate).strip()
        t_stt_end = time.perf_counter()

        if not user_text:
            window.add_message("assistant", "Não consegui escutar, tente novamente.")
            window.set_active(False)
            window.set_status("Aguardando...")
            return

        window.add_message("user", user_text)

        if user_text.lower().strip(".,!? ") in EXIT_COMMANDS:
            window.add_message("assistant", "Ate mais.")
            window.set_active(False)
            window.set_status("Encerrado")
            window.hide()
            session_ended.set()
            return

        window.set_status("Pensando...")
        try:
            response = jarvis.handle_message(user_text)
        except genai_errors.APIError as e:
            window.add_message("assistant", f"(erro ao falar com o Gemini, tente novamente - {e})")
            window.set_active(False)
            window.set_status("Em espera")
            window.enable_mic()
            session_ended.set()
            return
        t_llm_end = time.perf_counter()

        window.add_message("assistant", response)

        window.set_status("Falando...")
        try:
            speak(tts, player, response)
        except Exception as e:
            window.add_message("assistant", f"(nao foi possivel reproduzir o audio: {e})")
        t_tts_end = time.perf_counter()

        print(
            "[timing] gravacao={:.2f}s transcricao={:.2f}s gemini={:.2f}s tts+fala={:.2f}s total={:.2f}s".format(
                t_record_end - t_record_start,
                t_stt_end - t_record_end,
                t_llm_end - t_stt_end,
                t_tts_end - t_llm_end,
                t_tts_end - t_record_start,
            )
        )

        window.set_active(False)
        window.set_status("Aguardando...")

    def on_ready(window: WebChatWindow) -> None:
        def wakeword_loop() -> None:
            nonlocal stt
            print("Carregando modelo de transcricao (Whisper)...")
            stt = WhisperSTT(model_size=config.WHISPER_MODEL_SIZE, language=config.LANGUAGE)

            print("Carregando detector de wake word ('Hey Jarvis')...")
            detector = WakeWordDetector(wakeword=config.WAKEWORD)

            print("Aguardando 'Hey Jarvis'...")
            while True:
                detector.wait_for_wakeword()
                session_ended.clear()
                window.show()
                window.add_message("assistant", "Pois nao?")
                handle_speak(window)

                # Aguarda "Jarvis" ser falado novamente enquanto o widget está aberto
                while not session_ended.is_set():
                    detector.wait_for_wakeword()
                    if not session_ended.is_set():
                        handle_speak(window)

                session_ended.wait()

        threading.Thread(target=wakeword_loop, daemon=True).start()

    def on_close(window: WebChatWindow) -> None:
        window.hide()
        session_ended.set()

    def on_f9() -> None:
        """Hotkey F9: escuta sem precisar falar 'Hey Jarvis'"""
        if not f9_lock.acquire(blocking=False):
            return  # Já está processando F9

        try:
            if window_ref is None or not window_ref.is_visible():
                return

            session_ended.clear()
            window_ref.show()
            threading.Thread(target=handle_speak, args=(window_ref,), daemon=True).start()
        finally:
            f9_lock.release()

    window = WebChatWindow(on_user_speak=handle_speak, on_ready=on_ready, on_close=on_close)
    window_ref = window

    # Registra hotkey F9 (escuta sem wake word)
    keyboard.add_hotkey("f9", on_f9)
    print("Hotkey F9 registrado: pressione F9 para escutar sem falar 'Hey Jarvis'")

    window.start(hidden=True)


if __name__ == "__main__":
    main()
