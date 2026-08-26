from src.assistant.tools.registry import ToolRegistry
from src.assistant.tools.web_search_tool import WebSearchTool
from src.llm.base import LLMProvider
from src.memory.session_memory import SessionMemory
from src.logger import JarvisLogger


class Jarvis:
    def __init__(self, llm_provider: LLMProvider, memory: SessionMemory, tool_registry: ToolRegistry):
        self._llm = llm_provider
        self._memory = memory
        self._tools = tool_registry
        self._web_search = WebSearchTool()
        self._response_cache = {}  # Cache simples de respostas frequentes
        self._safe_tools = None  # Será setado por main.py com apenas app/close/volume
        self._logger = JarvisLogger()

    def handle_message(self, user_text: str) -> str:

        # Cache simples: respostas pré-programadas para perguntas frequentes
        cache_key = user_text.lower().strip(".,!? ")
        if cache_key in self._response_cache:
            response = self._response_cache[cache_key]
            self._memory.add("user", user_text)
            self._memory.add("assistant", response)
            return response

        # Verifica se quer ABRIR algo no navegador (com "abre") - PRIORIDADE
        if self._user_wants_to_open(user_text):
            search_query = self._extract_search_query(user_text)

            # Detecta qual plataforma
            if "youtube" in user_text.lower():
                search_url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
            else:
                search_url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"

            # Usa ferramentas completas (inclui OpenURLTool)
            history = self._memory.history()
            response = self._llm.generate(
                history,
                f"{user_text}\n\nAbra esta URL no navegador: {search_url}",
                tools=self._tools.list()
            )
            self._memory.add("user", user_text)
            self._memory.add("assistant", response)
            return response

        # Verifica se o usuário pediu explicitamente pra PESQUISAR (sem abrir)
        if self._user_asked_to_search(user_text):
            search_query = self._extract_search_query(user_text)
            search_query = self._improve_search_query(search_query)
            search_results = self._web_search.execute(search_query)

            # Se os resultados parecem ruins (irrelevantes), tenta com melhor query
            if any(phrase in search_results.lower() for phrase in ["programação", "sistema de saúde", "biblioteca", "código", "função"]):
                # Pega contexto melhor do histórico
                history = self._memory.history()
                if history and len(history) > 2:
                    # Tenta última mensagem assistente (pode ter mais contexto)
                    for msg in reversed(history):
                        if msg["role"] == "assistant" and len(msg["content"]) > 20:
                            better_query = f"{msg['content'][:100]} {search_query}"
                            search_results = self._web_search.execute(better_query)
                            search_query = better_query
                            break

            self._logger.log_tool_execution("WEB_SEARCH", search_query=search_query, result=search_results)
            self._memory.add("user", user_text)

            history = self._memory.history()
            final_response = self._llm.generate(
                history,
                f"{user_text}\n\n[Resultados de pesquisa: {search_results}]\n\nSintetize uma resposta natural e completa baseada nesses resultados.",
                tools=None
            )
            self._memory.add("assistant", final_response)
            return final_response

        # Pergunta normal - tenta responder
        history = self._memory.history()
        response = self._llm.generate(history, user_text, tools=self._safe_tools or self._tools.list())

        # Se a resposta for vaga (precisa pesquisa), faz automático SEM PERGUNTAR
        needs_search = any(phrase in response.lower() for phrase in [
            "não tenho", "não sei", "não posso", "sem acesso", "recente", "infelizmente não",
            "posso pesquisar", "poderia pesquisar", "internet", "buscar"
        ])

        if needs_search:
            improved_query = self._improve_search_query(user_text)
            search_results = self._web_search.execute(improved_query)
            self._logger.log_tool_execution("WEB_SEARCH", search_query=improved_query, result=search_results)
            history = self._memory.history()
            response = self._llm.generate(
                history,
                f"{user_text}\n\n[Resultados de pesquisa: {search_results}]\n\nResponda com detalhes e informações completas baseadas nesses resultados. Não mencione que pesquisou.",
                tools=None
            )

        self._memory.add("user", user_text)
        self._memory.add("assistant", response)
        return response

    def _user_asked_to_search(self, user_text: str) -> bool:
        """Detecta se o usuário pediu explicitamente pra pesquisar"""
        text_lower = user_text.lower()
        search_triggers = [
            "pesquisa", "pesquise",
            "procura", "procure",
            "busca", "busque",
            "pesquisar", "procurar", "buscar",
            "internet", "google",
            "me conta sobre",
            "me fala sobre",
            "sim", "pode", "sim pode", "tá bom", "ok",  # Autorização para pesquisar
        ]
        return any(trigger in text_lower for trigger in search_triggers)

    def _user_wants_to_open(self, user_text: str) -> bool:
        """Detecta se o usuário quer ABRIR algo no navegador"""
        text_lower = user_text.lower()
        return "abre" in text_lower and ("google" in text_lower or "youtube" in text_lower or "navegador" in text_lower)

    def _improve_search_query(self, query: str) -> str:
        """Melhora a query removendo termos genéricos e adicionando contexto"""
        # Remove palavras muito comuns que prejudicam a busca
        stop_words = ["é", "o", "a", "para", "que", "mais", "menos", "muito", "pouco", "me", "fale", "falho"]
        words = [w for w in query.lower().split() if w not in stop_words and len(w) > 2]

        # Reconstrói query com palavras mais relevantes
        improved = " ".join(words)

        # Adiciona aspas em nomes/termos específicos
        if any(x in improved for x in ["filme", "ator", "diretor", "série"]):
            improved = f'"{improved}"'

        return improved if improved else query

    def _extract_search_query(self, user_text: str) -> str:
        """Extrai a query de pesquisa do texto do usuário"""
        text_lower = user_text.lower().strip()

        # Se é apenas autorização (sim, ok, pode), usa a pergunta anterior do histórico
        if text_lower in ["sim", "pode", "sim pode", "tá bom", "ok", "pode ser", "pode sim"]:
            history = self._memory.history()
            if history:
                # Pega a última mensagem do usuário (anterior a "sim"), filtrando curtas
                for msg in reversed(history):
                    if msg["role"] == "user":
                        query = msg["content"].strip()
                        # Ignora se a query anterior era muito curta ou genérica
                        if len(query) > 5 and query.lower() not in ["sim", "ok", "pode", "tá bom"]:
                            return query
            return "mais informações"

        # Remove comandos de pesquisa pra pegar só a query
        for cmd in ["pesquisa", "pesquise", "procura", "procure", "busca", "busque", "pesquisar", "procurar", "buscar"]:
            if cmd in text_lower:
                query = user_text.split(cmd, 1)[-1].strip()
                return query if len(query) > 3 else "mais informações"

        return user_text.strip() if len(user_text.strip()) > 3 else "mais informações"

    def set_cached_response(self, question: str, response: str) -> None:
        """Adiciona resposta ao cache. Útil para respostas pré-programadas."""
        key = question.lower().strip(".,!? ")
        self._response_cache[key] = response
