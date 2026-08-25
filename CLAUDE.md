# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Jarvis is a local voice assistant for Windows, built in Python. It runs as a background process listening for the wake word "Hey Jarvis", then opens a chat interface (HTML/CSS/SVG UI via WebView2) for voice interaction. The flow is:

1. **Wake word detection** (openwakeword via ONNX Runtime)
2. **Audio recording** (sounddevice)
3. **Speech-to-text** (Faster Whisper, local)
4. **LLM processing** (Google Gemini API)
5. **Text-to-speech** (Edge TTS)
6. **Chat UI** (WebView2 + custom web interface)

## Setup & Commands

### Initial Setup
```powershell
cd C:\Users\Pichau\Documents\JarvisM
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Run the Application
```powershell
python src\main.py
```

The app starts hidden, waiting for "Hey Jarvis". On first run, models are downloaded (~460MB for Whisper).

### Environment Configuration
Copy `.env.example` to `.env` and configure:
- `GEMINI_API_KEY` — Required. Get from Google AI Studio.
- `GEMINI_MODEL` — Default: `gemini-flash-lite-latest` (using "lite" variant due to quota limits).
- `WHISPER_MODEL_SIZE` — Default: `small` (~460MB).
- `LANGUAGE` — Default: `pt` (Portuguese).
- `TTS_VOICE` — Default: `pt-BR-FranciscaNeural` (can use other pt-BR Edge voices).
- `WAKEWORD` — Default: `hey_jarvis`.
- `JARVIS_SYSTEM_PROMPT` — Custom system instruction for Jarvis behavior.

## Architecture

### Core Modules

**`src/main.py`** — Entry point. Orchestrates:
- Wakeword detection loop (background thread)
- Window lifecycle (show/hide on wake/exit)
- Audio recording → STT → LLM → TTS pipeline
- Timing instrumentation for each stage

**`src/assistant/jarvis.py`** — Core assistant class:
- Handles user messages via `handle_message(user_text)`
- Detects web search intent (keywords: "pesquisa", "me fala sobre", "procura", "busca", "internet", "google", etc.)
- Executes web search if explicitly requested, passes results to LLM
- Passes history to LLM, then stores in memory
- Integrates with ToolRegistry for tool execution

**`src/llm/gemini_provider.py`** — LLM abstraction:
- Implements `LLMProvider` base class
- Wraps Google Genai client
- Manages system instruction and message history
- Handles tool invocations from LLM responses

**`src/gui/webview_window.py`** — WebView2 window management:
- Loads `src/gui/web/index.html` (chat UI)
- Handles show/hide, status updates, message rendering
- Bridges Python ↔ JavaScript for mic button clicks

**`src/stt/whisper_stt.py`** — Speech-to-text:
- Local Faster Whisper model
- Lazy-loaded on first use
- Auto-downloads model on first run

**`src/tts/edge_tts_engine.py`** — Text-to-speech:
- Edge TTS (requires internet)
- Synthesizes to MP3 file, then plays via AudioPlayer

**`src/wakeword/detector.py`** — Wake word detection:
- Uses openwakeword ONNX model
- Blocks until "Hey Jarvis" is detected

**`src/memory/session_memory.py`** — Conversation history:
- Stores user/assistant messages in memory
- Provides history to LLM for context

**`src/audio/`** — Audio I/O:
- `recorder.py` — Captures microphone input via sounddevice
- `player.py` — Plays audio files via playsound3

**`src/assistant/tools/`** — Tool system:
- `registry.py` — ToolRegistry for registering and listing available tools
- `base.py` — Base Tool class that LLM-compatible tools extend
- Tool implementations: see Tools section below

### Tools & Integrations

The tool system allows Jarvis to execute actions beyond just conversation:

**Registered Tools** (in `src/main.py`):
- **OpenAppTool** — Launches Windows applications by name (e.g., "Abre o Chrome")
- **CloseAppTool** — Closes running applications by process name
- **OpenURLTool** — Opens URLs in the default browser
- **VolumeTool** — Controls system volume (get/set level, mute/unmute)

**Auto-triggered Tools**:
- **WebSearchTool** — Triggered when user mentions search keywords ("pesquisa", "me fala sobre", "procura", "busca", "internet", "google"). Uses DuckDuckGo Search (ddgs) to find results, passes them to LLM for synthesis.

**App Launch Configuration** (in `src/config.py`):
The `APPS` dict defines which applications can be launched via voice:
```python
APPS = {
    "chrome": {"search": "Chrome", "process": "chrome.exe"},
    "discord": {"search": "Discord", "process": "Discord.exe"},
    "spotify": {"search": "Spotify", "process": "Spotify.exe"},
    "steam": {"search": "Steam", "process": "steam.exe"},
    "epicgames": {"search": "Epic Games Launcher", "process": "EpicGamesLauncher.exe"},
    "riot": {"search": "Riot Client", "process": "RiotClientServices.exe"},
    "whatsapp": {"search": "WhatsApp", "process": "WhatsApp.exe"},
}
```

### Data Flow

```
Wake Word → Audio Record → STT → LLM (with history) → TTS → Play
                                    ↓
                           Save to SessionMemory
                                    ↓
                           Tool Execution (if needed)
```

## Key Design Points

- **Stage-based development**: Features are added in stages (see memory for current stage).
- **Abstraction layers**: LLMProvider, STTBase, TTSBase allow swapping implementations.
- **Tool registry**: Tools are registered at startup in `main.py` and passed to the LLM for decision-making.
- **Web search integration**: Smart trigger detection — user keywords ("pesquisa", "me fala sobre", etc.) automatically activate web search via DuckDuckGo, results passed to LLM for synthesis.
- **Portuguese-first**: UI and prompts are in pt-BR; can be adapted to other languages via config.
- **Customizable system prompt**: `JARVIS_SYSTEM_PROMPT` env var allows full control over assistant behavior and instructions (see `.env.example` for default).
- **Quota management**: Gemini "lite" model is used to avoid exhausting free tier quota (429 errors = daily quota exhausted).

## Development Tips

### Adding a New Tool

1. Create a new file in `src/assistant/tools/` (e.g., `my_tool.py`)
2. Inherit from `src/assistant/tools/base.py:Tool`
3. Implement `name`, `description`, and `execute(self, **kwargs)` 
4. Register it in `src/main.py` before creating Jarvis:
   ```python
   tools.register(MyTool())
   ```

### Debugging

- Enable debug prints in `src/main.py` by adding `print()` statements before each stage
- Check console output for timing info (reveals which stage is slow)
- Inspect `.env` values to confirm they match expectations
- Use `WebView2 DevTools` (F12 in the chat window) to debug UI/JavaScript

## Common Issues

- **No internet**: Wake word & STT work offline, but TTS and LLM require internet.
- **Model downloads slow**: First run downloads ~460MB for Whisper. Cached after.
- **API quota exceeded (429)**: Happens with Gemini free tier. Wait 24h or swap API key.
- **WebView2 not rendering correctly**: Requires internet to load fonts from Google Fonts.
- **Tool not triggering**: Verify tool is registered in `main.py` and LLM has permission to call it (check Gemini API response).

## Testing Notes

- **No automated tests** currently; manual testing via UI.
- **Timing instrumentation**: Each interaction prints stage timings to console:
  ```
  [timing] gravacao=X.XXs transcricao=X.XXs gemini=X.XXs tts+fala=X.XXs total=X.XXs
  ```
  Use this to diagnose bottlenecks (typically TTS/network latency).

### Manual Testing Workflow

1. **Basic flow**: Say "Hey Jarvis" → ask a simple question → verify response plays
2. **Web search**: Say "Hey Jarvis" → "Pesquisa qual é o filme em cartaz?" → verify search results are synthesized
3. **Tool use**: "Abre o Chrome" or "Fecha o Discord" → verify app launch/close
4. **Error handling**: 
   - Mute mic and say "Hey Jarvis" → should show "Não consegui escutar"
   - Disable internet → LLM should error gracefully
   - Exhaust API quota → should show "erro ao falar com o Gemini"
