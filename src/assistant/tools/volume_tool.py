from pycaw.pycaw import AudioUtilities

from src.assistant.tools.base import Tool


class VolumeTool(Tool):
    name = "controlar_volume"
    description = "Controla o volume master do Windows (aumenta, diminui, define, muta, desmuta)"
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["definir", "aumentar", "diminuir", "mutar", "desmutar"],
                "description": "Ação a realizar no volume"
            },
            "nivel": {
                "type": "integer",
                "description": "Nível de volume (0-100) para 'definir', ou quantidade de mudança para 'aumentar'/'diminuir' (padrão 10)",
                "minimum": 0,
                "maximum": 100
            }
        },
        "required": ["action"]
    }

    def execute(self, **kwargs) -> str:
        action = kwargs.get("action", "").lower()
        nivel = kwargs.get("nivel", 10)

        try:
            devices = AudioUtilities.GetSpeakers()
            volume = devices.EndpointVolume

            current_scalar = volume.GetMasterVolumeLevelScalar()
            current_percent = int(current_scalar * 100)

            if action == "definir":
                target_scalar = nivel / 100.0
                volume.SetMasterVolumeLevelScalar(target_scalar, None)
                return f"Volume ajustado para {nivel}%."

            elif action == "aumentar":
                new_scalar = min(1.0, current_scalar + (nivel / 100.0))
                volume.SetMasterVolumeLevelScalar(new_scalar, None)
                new_percent = int(new_scalar * 100)
                return f"Volume aumentado de {current_percent}% para {new_percent}%."

            elif action == "diminuir":
                new_scalar = max(0.0, current_scalar - (nivel / 100.0))
                volume.SetMasterVolumeLevelScalar(new_scalar, None)
                new_percent = int(new_scalar * 100)
                return f"Volume diminuído de {current_percent}% para {new_percent}%."

            elif action == "mutar":
                volume.SetMute(True, None)
                return "Som mutado."

            elif action == "desmutar":
                volume.SetMute(False, None)
                return "Som desmutado."

            else:
                return f"Ação desconhecida: {action}"

        except Exception as e:
            return f"Erro ao controlar volume: {e}"
