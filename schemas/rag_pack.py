from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


LLMProvider = Literal["ollama", "openai", "anthropic", "groq"]
EmbeddingProvider = Literal["sentence-transformers", "openai"]


class RagPackCreate(BaseModel):
    name: str
    description: Optional[str] = None

    # Embedding
    embedding_provider: EmbeddingProvider = "sentence-transformers"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_api_key: Optional[str] = None

    # Retriever
    retriever: str = "chroma"
    top_k: int = 5

    # LLM
    llm_provider: LLMProvider = "ollama"
    llm_model: str = "llama3"
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = "http://localhost:11434"
    llm_temperature: float = 0.2
    llm_max_tokens: int = 1024

    # Prompt
    system_prompt: Optional[str] = None


class RagPackUpdate(BaseModel):
    description: Optional[str] = None
    embedding_provider: Optional[EmbeddingProvider] = None
    embedding_model: Optional[str] = None
    embedding_api_key: Optional[str] = None
    retriever: Optional[str] = None
    top_k: Optional[int] = None
    llm_provider: Optional[LLMProvider] = None
    llm_model: Optional[str] = None
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    llm_temperature: Optional[float] = None
    llm_max_tokens: Optional[int] = None
    system_prompt: Optional[str] = None


class RagPackResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    embedding_provider: str
    embedding_model: str
    retriever: str
    top_k: int
    llm_provider: str
    llm_model: str
    llm_base_url: Optional[str]
    llm_temperature: float
    llm_max_tokens: int
    system_prompt: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    query: str
    pack: str  # pack name
    top_k: Optional[int] = None  # override pack default


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]
    pack: str
    model: str
