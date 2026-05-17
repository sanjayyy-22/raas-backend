from typing import Protocol, runtime_checkable
from models.rag_pack import RagPack


@runtime_checkable
class EmbedderProtocol(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class SentenceTransformerEmbedder:
    _instances: dict = {}

    def __init__(self, model_name: str):
        self.model_name = model_name
        if model_name not in self.__class__._instances:
            from sentence_transformers import SentenceTransformer
            self.__class__._instances[model_name] = SentenceTransformer(model_name)
        self._model = self.__class__._instances[model_name]

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._model.encode(texts, show_progress_bar=False).tolist()


class OpenAIEmbedder:
    def __init__(self, model: str, api_key: str):
        from openai import OpenAI
        self._client = OpenAI(api_key=api_key)
        self.model = model

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(input=texts, model=self.model)
        return [item.embedding for item in response.data]


def get_embedder(pack: RagPack) -> EmbedderProtocol:
    provider = pack.embedding_provider

    if provider == "sentence-transformers":
        return SentenceTransformerEmbedder(pack.embedding_model)

    elif provider == "openai":
        if not pack.embedding_api_key:
            raise ValueError("OpenAI embedding requires an API key in the pack config")
        return OpenAIEmbedder(pack.embedding_model, pack.embedding_api_key)

    else:
        raise ValueError(f"Unknown embedding provider: {provider}")
