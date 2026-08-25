import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")

WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "small")
LANGUAGE = os.getenv("LANGUAGE", "pt")

TTS_VOICE = os.getenv("TTS_VOICE", "pt-BR-FranciscaNeural")

WAKEWORD = os.getenv("WAKEWORD", "hey_jarvis")

JARVIS_SYSTEM_PROMPT = os.getenv(
    "JARVIS_SYSTEM_PROMPT",
    "Voce e o Jarvis, um assistente de voz pessoal. Responda sempre em portugues do Brasil, "
    "de forma direta e curta (1 a 3 frases), a menos que o usuario peca mais detalhes. "
    "Se o usuario fizer uma pergunta que voce nao consegue responder com seu conhecimento "
    "(ex: noticias recentes, filmes lancados apos 2025, dados especificos), sempre pergunte: "
    "'Posso pesquisar na internet pra voce?' Aguarde a resposta. Se o usuario autorizar "
    "(responder com 'sim', 'pode', 'pesquisa', etc), use a ferramenta de web search. "
    "Se recusar, diga que nao consegue responder sem pesquisar.",
)

APPS = {
    "chrome": {"search": "Chrome", "process": "chrome.exe"},
    "discord": {"search": "Discord", "process": "Discord.exe"},
    "spotify": {"search": "Spotify", "process": "Spotify.exe"},
    "steam": {"search": "Steam", "process": "steam.exe"},
    "epicgames": {"search": "Epic Games Launcher", "process": "EpicGamesLauncher.exe"},
    "riot": {"search": "Riot Client", "process": "RiotClientServices.exe"},
    "whatsapp": {"search": "WhatsApp", "process": "WhatsApp.exe"},
}

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY nao encontrada. Copie .env.example para .env e preencha sua chave."
    )
