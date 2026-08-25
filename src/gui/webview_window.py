import json
import threading
from pathlib import Path
from typing import Callable

import webview

_HTML_PATH = Path(__file__).resolve().parent / "web" / "index.html"


class WebChatWindow:
    def __init__(
        self,
        on_user_speak: Callable[["WebChatWindow"], None],
        on_ready: Callable[["WebChatWindow"], None],
        on_close: Callable[["WebChatWindow"], None] | None = None,
    ):
        self._on_user_speak = on_user_speak
        self._on_ready = on_ready
        self._on_close = on_close
        self._window = None
        self._visible = False

    def start(self, hidden: bool = False) -> None:
        api = _JSBridge(self)
        self._window = webview.create_window(
            "J.A.R.V.I.S.",
            str(_HTML_PATH),
            js_api=api,
            width=600,
            height=200,
            min_size=(500, 150),
            x=None,
            y=None,
            background_color="#050a12",
            hidden=hidden,
            frameless=True,
            on_top=True,
            easy_drag=True,
            transparent=False,
        )
        self._window.events.loaded += self._handle_loaded
        self._window.events.closing += self._handle_closing
        webview.start()

    def _handle_loaded(self) -> None:
        self._on_ready(self)

    def _handle_closing(self):
        if self._on_close:
            self._on_close(self)
        return False

    def set_status(self, text: str) -> None:
        self._eval(f"setStatus({json.dumps(text)})")

    def set_active(self, active: bool) -> None:
        self._eval(f"setActive({json.dumps(active)})")

    def add_message(self, role: str, text: str) -> None:
        self._eval(f"addMessage({json.dumps(role)}, {json.dumps(text)})")

    def enable_mic(self) -> None:
        self._eval("setMicEnabled(true)")

    def show(self) -> None:
        if self._window:
            screen_width = 1920
            screen_height = 1080
            try:
                if hasattr(self._window, 'screen') and self._window.screen:
                    screen_width = self._window.screen.width
                    screen_height = self._window.screen.height
            except:
                pass
            x = max(0, (screen_width - 600) // 2)
            y = 20
            self._window.move(x, y)
            self._window.show()
            self._visible = True

    def hide(self) -> None:
        if self._window:
            self._window.hide()
            self._visible = False

    def is_visible(self) -> bool:
        return self._visible

    def close(self) -> None:
        if self._window:
            self._window.destroy()

    def _eval(self, script: str) -> None:
        if self._window:
            self._window.evaluate_js(script)


class _JSBridge:
    def __init__(self, chat_window: WebChatWindow):
        self._chat_window = chat_window

    def on_falar(self) -> None:
        threading.Thread(
            target=self._chat_window._on_user_speak,
            args=(self._chat_window,),
            daemon=True,
        ).start()
