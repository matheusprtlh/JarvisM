from abc import ABC, abstractmethod


class TextToSpeech(ABC):
    @abstractmethod
    def synthesize_to_file(self, text: str, path: str) -> None:
        """Sintetiza o texto em audio e salva no arquivo indicado."""
        raise NotImplementedError
