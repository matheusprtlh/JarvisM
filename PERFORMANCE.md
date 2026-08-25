# Performance Optimizations

## Otimizações Implementadas

### 1. Gravação mais rápida (recorder.py)
- `SILENCE_LIMIT_FRAMES` reduzido de 8 → 5 frames
- Economia: ~90ms por gravação
- Detecta fim de fala 150ms após silêncio (era 240ms)

### 2. TTS com event loop persistente (edge_tts_engine.py)
- asyncio loop roda em thread separada
- Elimina overhead de criar novo event loop a cada síntese
- Economia: ~50-100ms por síntese
- Total de sínteses na sessão economiza múltiplos segundos

### 3. GPU auto-detect no Whisper (whisper_stt.py)
- Detecta CUDA automaticamente se torch disponível
- Usa float16 em GPU (mais rápido), int8 em CPU
- Potencial ganho: 30-60% mais rápido em GPUs NVIDIA
- Fallback automático pra CPU se indisponível

### 4. Cache de respostas (jarvis.py)
- Respostas pré-programadas em `_response_cache`
- Respostas frequentes retornam instantaneamente (0 latência LLM)
- Use `jarvis.set_cached_response(question, response)` no main.py

## Ajustes Adicionais Possíveis

### Aumentar VAD aggressiveness
```python
# Em main.py, recorder init:
recorder = MicRecorder(vad_aggressiveness=3)  # 1-3, mais agressivo = mais rápido
```
- VAD 3 detecta fala mais rapidamente mas pode descartar fala suave
- VAD 1 é mais conservador

### Reduzir tempo máximo de gravação
```python
# Em recorder.py:
MAX_RECORD_SECONDS = 10  # era 15, economiza tempo em gravações longas
```

### Cache de web search
Web search já cacheia via DuckDuckGo, mas adicionar cache local:
```python
# Em jarvis.py init:
self._search_cache = {}
```

## Benchmark de Latência

Medições esperadas pós-otimização (em segundos):

```
[timing] gravacao=1.0s transcricao=1.5s gemini=2.0s tts+fala=1.5s total=6.0s
```

Ganhos aprox:
- Gravação: -0.09s (150ms silence)
- TTS: -0.05s (event loop reutilização)
- Transcrição: -30% em GPU (0.9s em vez de 1.5s em CPU)

**Total esperado com GPU: ~4.5s (era ~6.5s)**

## Testando Performance

1. Execute `python src\main.py` normalmente
2. Observe `[timing]` output no console
3. Procure por redução em cada stage
4. GPU detectada? Procure por "cuda" nos logs da primeira execução

## Notas

- Whisper: GPU NVIDIA (CUDA) requer cuDNN e torch cu116/cu121
- Se torch não tiver CUDA, fallback automático pra CPU (int8)
- TTS beneficia mais da otimização de event loop (menos overhead)
- Cache só ajuda respostas que você programa, não LLM responses
