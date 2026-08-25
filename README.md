# Jarvis — Assistente de Voz Local (MVP)

Assistente pessoal local, construído em etapas. Etapa atual: o programa roda em segundo plano escutando o microfone; ao dizer **"Hey Jarvis"**, uma janela de chat em HTML/CSS/SVG (HUD cyberpunk, renderizada via `pywebview`/WebView2) aparece e já começa a te ouvir; sua fala é transcrita (Whisper local) e enviada ao Jarvis (Gemini); a resposta aparece na tela e também é falada em voz alta (edge-tts).

A interface usa o WebView2 Runtime, que já vem pré-instalado no Windows 10/11 — não precisa instalar nada extra pra isso. Ela também carrega fontes do Google Fonts (Orbitron, Rajdhani, Share Tech Mono), então precisa de internet pra abrir com a aparência correta.

## Setup (Windows / PowerShell)

```powershell
cd C:\Users\Pichau\Documents\JarvisM
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuração

1. Copie `.env.example` para `.env` (já existe um `.env` com placeholder — só edite ele).
2. Abra `.env` e coloque sua chave real:

```
GEMINI_API_KEY=sua_chave_aqui
GEMINI_MODEL=gemini-flash-lite-latest
WHISPER_MODEL_SIZE=small
LANGUAGE=pt
TTS_VOICE=pt-BR-FranciscaNeural
WAKEWORD=hey_jarvis
```

`TTS_VOICE` pode ser trocada por outras vozes em PT-BR do Edge, ex: `pt-BR-AntonioNeural` (masculina). O TTS (edge-tts) precisa de internet para funcionar.

`GEMINI_MODEL`: usamos a variante "lite" porque o modelo "cheio" (`gemini-3.6-flash`) tem cota gratuita de só 20 requisições/dia — fácil de estourar. A variante lite tem cota própria, bem mais generosa, e ainda responde rápido. Se aparecer erro `429 RESOURCE_EXHAUSTED` mesmo assim, é a cota do dia que acabou — espere ou troque de chave.

## Rodar

```powershell
python src\main.py
```

Na primeira execução, o modelo Whisper (`small`, ~460MB) e os modelos de wake word (`openwakeword`, poucos MB) são baixados automaticamente — isso só acontece uma vez, depois ficam em cache local.

O programa inicia sem nenhuma janela visível, carregando os modelos em segundo plano (acompanhe pelo console). Quando aparecer "Aguardando 'Hey Jarvis'..." no console, diga **"Hey Jarvis"** — a janela abre sozinha e já começa a gravar sua pergunta. A gravação para sozinha quando você fica em silêncio por um instante.

Depois da primeira pergunta, a janela continua aberta: use o botão "FALAR" pra continuar a conversa sem precisar repetir "Hey Jarvis". Diga "sair" (ou feche a janela pelo X) para encerrar a conversa — a janela se esconde e o programa volta a escutar em segundo plano, esperando o próximo "Hey Jarvis" (ele continua rodando, não precisa rodar o comando de novo). Pra encerrar o programa de vez, feche a janela do terminal onde ele foi iniciado (ou Ctrl+C nela).
