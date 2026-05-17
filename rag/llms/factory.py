from typing import Protocol, runtime_checkable
from models.rag_pack import RagPack


@runtime_checkable
class LLMProtocol(Protocol):
    def generate(self, system: str, user: str) -> str: ...


class OllamaLLM:
    def __init__(self, model: str, base_url: str, temperature: float, max_tokens: int):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> str:
        import httpx
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }
        response = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=120)
        response.raise_for_status()
        return response.json()["message"]["content"]


class OpenAILLM:
    def __init__(self, model: str, api_key: str, temperature: float, max_tokens: int):
        from openai import OpenAI
        self._client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> str:
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content


class AnthropicLLM:
    def __init__(self, model: str, api_key: str, temperature: float, max_tokens: int):
        import anthropic
        self._client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> str:
        response = self._client.messages.create(
            model=self.model,
            system=system,
            messages=[{"role": "user", "content": user}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.content[0].text


class GroqLLM:
    def __init__(self, model: str, api_key: str, temperature: float, max_tokens: int):
        from groq import Groq
        self._client = Groq(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> str:
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content


def get_llm(pack: RagPack) -> LLMProtocol:
    provider = pack.llm_provider
    model = pack.llm_model
    temperature = pack.llm_temperature
    max_tokens = pack.llm_max_tokens

    if provider == "ollama":
        base_url = pack.llm_base_url or "http://localhost:11434"
        return OllamaLLM(model, base_url, temperature, max_tokens)

    elif provider == "openai":
        if not pack.llm_api_key:
            raise ValueError("OpenAI LLM requires an API key in the pack config")
        return OpenAILLM(model, pack.llm_api_key, temperature, max_tokens)

    elif provider == "anthropic":
        if not pack.llm_api_key:
            raise ValueError("Anthropic LLM requires an API key in the pack config")
        return AnthropicLLM(model, pack.llm_api_key, temperature, max_tokens)

    elif provider == "groq":
        if not pack.llm_api_key:
            raise ValueError("Groq LLM requires an API key in the pack config")
        return GroqLLM(model, pack.llm_api_key, temperature, max_tokens)

    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
