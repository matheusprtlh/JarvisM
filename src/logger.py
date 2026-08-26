import os
from datetime import datetime


class JarvisLogger:
    def __init__(self, log_file: str = "jarvis_log.txt"):
        self.log_file = log_file
        self._ensure_file()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", encoding="utf-8") as f:
                f.write(f"[LOG INICIADO] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

    def log_user_message(self, user_text: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        message = f"[{timestamp}] VOCÊ: {user_text}\n"
        self._write(message)
        print(message.strip())

    def log_assistant_response(self, response: str, tool_used: str = None) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        tool_info = f" [TOOL: {tool_used}]" if tool_used else ""
        message = f"[{timestamp}] JARVIS: {response}{tool_info}\n"
        self._write(message)
        print(message.strip())

    def log_tool_execution(self, tool_name: str, args: dict = None, result: str = None, search_query: str = None) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        if tool_name == "WEB_SEARCH" and search_query:
            message = f"[{timestamp}] 🔍 PESQUISA: {search_query}\n  Resultado: {result[:200]}...\n"
        else:
            message = f"[{timestamp}] ⚙️ TOOL: {tool_name}\n"
            if args:
                message += f"  Args: {args}\n"
            if result:
                message += f"  Resultado: {result}\n"
        self._write(message)
        print(message.strip())

    def _write(self, message: str) -> None:
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(message + "\n")
