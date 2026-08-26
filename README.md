# 🎙️ Jarvis — Assistente de Voz Local para Windows

Um assistente pessoal local e inteligente para Windows. Diga **"Hey Jarvis"** para ativar, fale o que quiser, e receba respostas de voz em tempo real. Tudo roda localmente — sem enviar áudio para a nuvem, apenas o texto da sua pergunta é processado.

## 🌟 Funcionalidades

### Core
- **Detecção de Wake Word** — Escuta continuamente "Hey Jarvis" sem necessidade de clicar em nada
- **Gravação de Áudio** — Captura automática do seu microfone quando o wake word é detectado
- **Transcrição Local** — Converte áudio em texto usando Whisper (roda local, sem internet necessária)
- **IA Inteligente** — Processa suas perguntas com Google Gemini API
- **Síntese de Voz** — Responde em voz alta usando Edge TTS (suporta múltiplas vozes em português)
- **Interface Gráfica** — Chat moderno em HUD cyberpunk (HTML/CSS/SVG via WebView2)
- **Memória de Conversa** — Mantém histórico da conversa para contexto

### Ferramentas Inteligentes (Voice Tools)

O Jarvis pode executar ações além de conversar:

#### 🔎 Busca na Internet
- **Ativa automaticamente** quando você menciona: "pesquisa", "me fala sobre", "procura", "busca", "internet", "google", etc.
- **Exemplo**: "Pesquisa qual é o filme em cartaz hoje"
- O Jarvis busca os resultados automaticamente e sintetiza a resposta para você
- Usa DuckDuckGo para privacidade

#### 💻 Abrir Aplicativos
- **Comando**: "Abre o [app]"
- **Aplicativos suportados**: Chrome, Discord, Spotify, Steam, Epic Games, Riot Client, WhatsApp
- **Exemplo**: "Abre o Chrome" → abre o navegador automaticamente

#### ❌ Fechar Aplicativos
- **Comando**: "Fecha o [app]"
- **Exemplo**: "Fecha o Discord"

#### 🔗 Abrir URLs
- **Comando**: "Abre [URL]"
- **Exemplo**: "Abre google.com"

#### 🔊 Controle de Volume
- **Aumentar**: "Aumenta o volume" ou "Volume 80"
- **Diminuir**: "Diminui o volume" ou "Volume 40"
- **Mutar**: "Muta o áudio"
- **Desmutar**: "Desmuta o áudio"
- **Ver nível**: "Qual é o volume?"

#### 📸 Tirar Screenshot
- **Comando**: "Tira um print", "Captura a tela", "Tira uma foto da tela"
- **Exemplo**: "Tira um print do que está na tela"
- Screenshot é salvo em `screenshots/` com timestamp no nome

## 📋 Requisitos

- **Windows 10/11** (com WebView2 — já pré-instalado)
- **Python 3.9+**
- **Microfone** (qualquer mic padrão do Windows)
- **Caixa de som ou headset** (para ouvir respostas)
- **Internet** (necessária para: Gemini API, Edge TTS, Busca na Internet; Whisper roda local)

## 🚀 Instalação Rápida

### 1. Clone ou baixe o projeto
```powershell
cd C:\Users\Pichau\Documents\JarvisM
```

### 2. Crie um ambiente virtual
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instale dependências
```powershell
pip install -r requirements.txt
```

## ⚙️ Configuração

### 1. Crie o arquivo `.env`
Copie `.env.example` para `.env`:
```powershell
Copy-Item .env.example -Destination .env
```

### 2. Configure suas credenciais e preferências
Abra `.env` no bloco de notas e preencha:

```env
# Google Gemini API (obrigatório)
GEMINI_API_KEY=sua_chave_aqui_do_google_ai_studio

# Modelo de IA (padrão recomendado)
GEMINI_MODEL=gemini-flash-lite-latest

# Transcrição (tamanho do modelo Whisper)
# Opções: tiny (~40MB), base (~140MB), small (~460MB), medium (~1.5GB)
WHISPER_MODEL_SIZE=small

# Idioma principal
LANGUAGE=pt

# Voz para síntese (Edge TTS)
# Vozes femininas: pt-BR-FranciscaNeural (padrão), pt-BR-MariaNeural
# Vozes masculinas: pt-BR-AntonioNeural, pt-BR-RicardoNeural
TTS_VOICE=pt-BR-FranciscaNeural

# Palavra-chave para ativar o assistente
WAKEWORD=hey_jarvis

# Instruções customizadas para o Jarvis (opcional)
# JARVIS_SYSTEM_PROMPT=Você é um assistente amigável...
```

### Como obter a chave do Google Gemini

1. Acesse [Google AI Studio](https://aistudio.google.com/app/apikeys)
2. Clique em "Criar uma nova chave de API"
3. Copie e cole em `GEMINI_API_KEY`
4. A chave é gratuita e vem com cota diária generosa (lite) — 429 errors = cota de hoje esgotada (aguarde 24h)

## ▶️ Como Usar

### Iniciar o Jarvis
```powershell
python src\main.py
```

Na primeira execução, os modelos são baixados (~460MB para Whisper + modelos de wake word). Isso leva alguns minutos, mas acontece apenas uma vez.

### Fluxo básico de uso

1. **Espere pela mensagem no console**: `"Aguardando 'Hey Jarvis'..."`
2. **Diga**: "Hey Jarvis" (a janela abre automaticamente)
3. **Fale sua pergunta** (a gravação para automaticamente quando você para)
4. **Ouça a resposta** (texto aparece na tela + voz alta)
5. **Continuar conversando**: 
   - Clique "FALAR" ou diga sua próxima pergunta
   - Ou diga "sair" para sair
6. **Encerrar**: Feche a janela (X) ou feche o terminal com Ctrl+C

### Exemplos de uso

#### Conversa simples
```
You: "Hey Jarvis"
[Janela abre]
You: "Como vai você?"
Jarvis: "Oi! Estou funcionando perfeitamente, obrigado por perguntar!"
```

#### Busca na internet
```
You: "Pesquisa o clima de São Paulo hoje"
Jarvis: [busca os resultados] "O clima de São Paulo hoje é..."
```

#### Usar uma ferramenta
```
You: "Abre o Chrome"
Jarvis: [abre o Chrome] "Chrome aberto"

You: "Aumenta o volume para 80"
Jarvis: "Volume ajustado para 80%"
```

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────┐
│ Escuta contínua (Wake Word Detector)        │ ← Roda 24/7 em background
└─────────────────────────────────────────────┘
                      ↓
            🎤 Diz "Hey Jarvis"
                      ↓
┌─────────────────────────────────────────────┐
│ Janela de Chat abre (WebView2)              │
│ Inicia gravação de áudio                    │
└─────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────┐
│ STT: Whisper (local) → converte áudio em    │
│ texto, detecta pausa automática              │
└─────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────┐
│ LLM: Gemini API processa texto com          │
│ histórico de conversa                       │
│ (detecta intent: web search, tools, etc)    │
└─────────────────────────────────────────────┘
                      ↓
        ┌─────────────┴──────────────┐
        ↓                            ↓
  ┌──────────────┐          ┌────────────────┐
  │ Resposta     │          │ Executar Tool  │
  │ normal       │          │ (app, volume,  │
  │              │          │ busca, etc)    │
  └──────────────┘          └────────────────┘
        ↓                            ↓
┌─────────────────────────────────────────────┐
│ TTS: Edge TTS → converte texto em áudio     │
│ (requer internet)                           │
└─────────────────────────────────────────────┘
                      ↓
        🔊 Áudio toca nos alto-falantes
        📝 Texto aparece no chat
```

## 🛠️ Estrutura do Projeto

```
JarvisM/
├── src/
│   ├── main.py              # Ponto de entrada, orquestra tudo
│   ├── config.py            # Configuração de apps e variáveis
│   ├── assistant/
│   │   ├── jarvis.py        # Core do assistente, lógica de mensagens
│   │   └── tools/           # Sistema de ferramentas
│   │       ├── base.py      # Classe base para tools
│   │       ├── registry.py  # Registro de ferramentas
│   │       ├── app_tool.py  # Abrir/fechar apps
│   │       ├── url_tool.py  # Abrir URLs
│   │       ├── volume_tool.py
│   │       └── web_search_tool.py
│   ├── llm/
│   │   ├── base.py          # Interface abstrata para LLMs
│   │   └── gemini_provider.py
│   ├── stt/
│   │   ├── base.py
│   │   └── whisper_stt.py   # Speech-to-text local
│   ├── tts/
│   │   ├── base.py
│   │   └── edge_tts_engine.py  # Text-to-speech
│   ├── wakeword/
│   │   └── detector.py      # Wake word detection
│   ├── audio/
│   │   ├── recorder.py      # Gravação de áudio
│   │   └── player.py        # Reprodução de áudio
│   ├── gui/
│   │   ├── webview_window.py   # Gerencia janela WebView2
│   │   └── web/
│   │       └── index.html      # Interface HUD
│   └── memory/
│       └── session_memory.py   # Histórico de conversa
├── .env.example             # Template de configuração
├── requirements.txt         # Dependências Python
└── README.md               # Este arquivo
```

## 🔧 Adicionando Novas Ferramentas

Quer que o Jarvis faça algo novo? É fácil:

### 1. Crie um arquivo em `src/assistant/tools/`
```python
# src/assistant/tools/my_tool.py
from .base import Tool

class MyTool(Tool):
    @property
    def name(self):
        return "minha_ferramenta"
    
    @property
    def description(self):
        return "Descrição do que a ferramenta faz"
    
    def execute(self, **kwargs):
        # Sua lógica aqui
        return "Resultado"
```

### 2. Registre em `src/main.py`
```python
from src.assistant.tools.my_tool import MyTool

tools.register(MyTool())
```

### 3. O Jarvis usará automaticamente!

## 🐛 Troubleshooting

### "Não consegui escutar" (sem áudio no microfone)
- ✅ Teste seu microfone: `Settings → Sound → Microphone`
- ✅ Aumente o volume do mic
- ✅ Teste em outro app (Discord, OBS, etc)

### Erro 429 do Gemini (cota esgotada)
- Você atingiu a cota diária da API
- Soluções:
  - Aguarde 24 horas
  - Use outra chave de API
  - Reduza o tamanho do modelo (não recomendado, afeta qualidade)

### Whisper demora muito (primeira execução)
- Na primeira vez, o modelo (~460MB) é baixado
- Isso é normal e acontece apenas uma vez
- Execuções seguintes são rápidas (model em cache)

### WebView2 não renderiza corretamente
- Você precisa de internet para carregar as fontes Google Fonts
- Conecte-se à internet e reinicie

### A janela não abre ao dizer "Hey Jarvis"
- Verifique se `WAKEWORD` em `.env` está correto
- Tente com mais clareza: "**Hey** **Jarvis**" (pausas curtas)
- Verifique o console para mensagens de erro

## 📊 Monitoramento de Performance

O Jarvis imprime tempos de execução após cada interação:
```
[timing] gravacao=2.30s transcricao=3.45s gemini=1.20s tts+fala=2.15s total=9.10s
```

- **gravação**: Quanto tempo você falou
- **transcrição**: Whisper processando áudio
- **gemini**: Chamada da API (internet)
- **tts+fala**: Síntese de voz + reprodução
- **total**: Tempo total da interação

Gargalos comuns:
- Internet lenta → TTS/Gemini lentos
- Microfone sensível → gravações longas

## 🔐 Privacidade

- ✅ Áudio **não é armazenado** (salvo temporariamente durante a gravação)
- ✅ Transcrição **roda localmente** (Whisper não envia dados)
- ✅ Apenas o **texto** é enviado ao Gemini
- ⚠️ Histórico é armazenado **em memória** (perdido ao fechar)
- ⚠️ Wake word detection usa modelo ONNX local (seguro)

## 📝 Notas de Desenvolvimento

### Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `GEMINI_API_KEY` | N/A | Chave da Google API (obrigatória) |
| `GEMINI_MODEL` | `gemini-flash-lite-latest` | Modelo de IA |
| `WHISPER_MODEL_SIZE` | `small` | Tamanho do modelo STT |
| `LANGUAGE` | `pt` | Código de idioma |
| `TTS_VOICE` | `pt-BR-FranciscaNeural` | Voz de síntese |
| `WAKEWORD` | `hey_jarvis` | Palavra-chave de ativação |
| `JARVIS_SYSTEM_PROMPT` | (padrão) | Instruções customizadas |

### Debugging

Para ver mais informações:
1. Abra `.env` e procure por `DEBUG` (adicione se não houver)
2. Acesse o DevTools da janela: **F12**
3. Verifique o console do Windows para logs

## 🤝 Contribuindo

Encontrou um bug? Quer sugerir uma feature? Abra uma issue!

## 📄 Licença

MIT License — use livremente!

---

**Feito com ❤️ para Windows**

Dúvidas? Abra uma issue no repositório!
