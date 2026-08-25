import os
import subprocess

from src.assistant.tools.base import Tool
from src import config


class OpenAppTool(Tool):
    name = "abrir_app"
    description = "Abre um app instalado no Windows (Chrome, Discord, Spotify, Steam, Epic Games, Riot, WhatsApp)"
    parameters = {
        "type": "object",
        "properties": {
            "app": {
                "type": "string",
                "enum": list(config.APPS.keys()),
                "description": "Nome do app a abrir"
            }
        },
        "required": ["app"]
    }

    def execute(self, **kwargs) -> str:
        app_name = kwargs.get("app", "").lower()

        if app_name not in config.APPS:
            return f"App '{app_name}' nao reconhecido."

        app_config = config.APPS[app_name]
        search_term = app_config["search"]

        try:
            cmd = f'Get-StartApps | Where-Object {{$_.Name -like "*{search_term}*"}} | Select-Object -First 1 -ExpandProperty AppID'
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", cmd],
                capture_output=True,
                text=True,
                timeout=10
            )

            app_id = result.stdout.strip()
            if not app_id:
                return f"App '{app_name}' nao encontrado instalado."

            os.startfile(f"shell:appsFolder\\{app_id}")
            return f"Abrindo {app_name}."

        except subprocess.TimeoutExpired:
            return f"Timeout ao procurar {app_name}."
        except Exception as e:
            return f"Erro ao abrir {app_name}: {e}"


class CloseAppTool(Tool):
    name = "fechar_app"
    description = "Fecha um app em execucao no Windows"
    parameters = {
        "type": "object",
        "properties": {
            "app": {
                "type": "string",
                "enum": list(config.APPS.keys()),
                "description": "Nome do app a fechar"
            }
        },
        "required": ["app"]
    }

    def execute(self, **kwargs) -> str:
        app_name = kwargs.get("app", "").lower()

        if app_name not in config.APPS:
            return f"App '{app_name}' nao reconhecido."

        app_config = config.APPS[app_name]
        process_name = app_config["process"]

        try:
            result = subprocess.run(
                ["taskkill", "/IM", process_name, "/F"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                return f"{app_name} foi fechado."
            elif "nao encontrado" in result.stderr.lower() or "not found" in result.stderr.lower():
                return f"{app_name} nao estava aberto."
            else:
                return f"{app_name} nao foi fechado (pode nao estar aberto)."

        except subprocess.TimeoutExpired:
            return f"Timeout ao fechar {app_name}."
        except Exception as e:
            return f"Erro ao fechar {app_name}: {e}"
