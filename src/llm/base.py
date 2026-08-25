from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, history: list[dict], user_message: str, tools: list | None = None) -> str:
        """Envia o historico + nova mensagem do usuario e retorna a resposta em texto."""
        raise NotImplementedError
