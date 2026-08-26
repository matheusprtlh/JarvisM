import os
from datetime import datetime

from PIL import ImageGrab

from src.assistant.tools.base import Tool

SCREENSHOTS_DIR = os.path.join(os.getcwd(), "screenshots")


class ScreenshotTool(Tool):
    name = "tirar_screenshot"
    description = "Tira uma captura de tela (print/screenshot) e salva em arquivo. Use quando o usuário pedir para 'tirar um print', 'capturar a tela', 'tirar uma foto da tela', etc."
    parameters = {
        "type": "object",
        "properties": {},
        "required": []
    }

    def execute(self, **kwargs) -> str:
        try:
            os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = os.path.join(SCREENSHOTS_DIR, filename)

            screenshot = ImageGrab.grab()
            screenshot.save(filepath)

            return f"Print salvo em screenshots/{filename}."
        except Exception as e:
            return f"Erro ao tirar screenshot: {e}"
