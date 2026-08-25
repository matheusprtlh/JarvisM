from ddgs import DDGS


class WebSearchTool:
    """Tool interna pra pesquisar na internet sem abrir browser"""

    def execute(self, query: str) -> str:
        """Pesquisa na internet e retorna top resultados formatados"""
        try:
            ddgs = DDGS()

            # Tenta com a query original
            results = list(ddgs.text(query, max_results=10))

            if not results:
                # Se nada, tenta simplificar a query (remove datas/números)
                simplified = " ".join([w for w in query.split() if not w.isdigit() and len(w) > 2])
                if simplified and simplified != query:
                    results = list(ddgs.text(simplified, max_results=10))

            if not results:
                return "Desculpa, não encontrei resultados na internet sobre isso."

            formatted = []
            for result in results[:5]:
                title = result.get("title", "").strip()
                body = result.get("body", "").strip()

                # Aceita mesmo que title ou body estejam vazios (pega o que tiver)
                if title or body:
                    content = f"{title}\n{body}" if title and body else (title or body)
                    formatted.append(content[:150] + "..." if len(content) > 150 else content)

            if not formatted:
                return "Encontrei resultados mas não consegui extrair as informações."

            final = "\n\n".join([f"{i}. {r}" for i, r in enumerate(formatted, 1)])
            return final

        except Exception as e:
            return f"Erro ao pesquisar: {str(e)}"
