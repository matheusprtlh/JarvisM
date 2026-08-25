import webbrowser


class OpenURLTool:
    name = "abrir_url"
    description = "Abre uma URL no navegador padrão. Exemplo: 'abre google.com', 'abre youtube.com'"
    parameters = {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "A URL ou domínio a abrir (ex: 'google.com', 'youtube.com', 'https://github.com')"
            }
        },
        "required": ["url"]
    }

    def execute(self, url: str) -> str:
        try:
            url = url.strip()
            if not url:
                return "URL vazia fornecida."

            if not url.startswith(("http://", "https://")):
                url = f"https://{url}"

            webbrowser.open(url)
            return f"Abrindo {url} no navegador..."

        except Exception as e:
            return f"Erro ao abrir URL: {e}"
