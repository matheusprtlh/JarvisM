from google import genai
from google.genai import types

from src.llm.base import LLMProvider

_ROLE_MAP = {"user": "user", "assistant": "model"}


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str, system_instruction: str | None = None):
        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._system_instruction = system_instruction

    def generate(self, history: list[dict], user_message: str, tools: list | None = None) -> str:
        contents = [
            {"role": _ROLE_MAP[msg["role"]], "parts": [{"text": msg["content"]}]}
            for msg in history
        ]
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        config_dict = {}
        if self._system_instruction:
            config_dict["system_instruction"] = self._system_instruction

        if tools:
            function_declarations = [
                types.FunctionDeclaration(
                    name=tool.name,
                    description=tool.description,
                    parameters=tool.parameters
                )
                for tool in tools
            ]
            config_dict["tools"] = [types.Tool(function_declarations=function_declarations)]

        config = types.GenerateContentConfig(**config_dict) if config_dict else None

        response = self._client.models.generate_content(
            model=self._model,
            contents=contents,
            config=config,
        )

        if not tools or not response.parts:
            return response.text

        for part in response.parts:
            if part.function_call:
                tool_name = part.function_call.name
                tool_args = dict(part.function_call.args) if part.function_call.args else {}

                tool_obj = None
                for t in tools:
                    if t.name == tool_name:
                        tool_obj = t
                        break

                if not tool_obj:
                    return f"Ferramenta '{tool_name}' não encontrada."

                try:
                    tool_result = tool_obj.execute(**tool_args)
                except Exception as e:
                    tool_result = f"Erro ao executar ferramenta: {e}"

                contents.append({"role": "model", "parts": [part]})
                contents.append({
                    "role": "user",
                    "parts": [types.Part.from_function_response(
                        name=tool_name,
                        response={"result": tool_result}
                    )]
                })

                final_response = self._client.models.generate_content(
                    model=self._model,
                    contents=contents,
                    config=config,
                )
                return final_response.text

        return response.text
