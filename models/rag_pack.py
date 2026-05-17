import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class RagPack(SQLModel, table=True):
    """
    A named RAG configuration owned by a user.
    Users configure which LLM, embedding model, and retriever to use.
    LLM API keys are stored per-pack so users can mix providers.
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    name: str = Field(index=True)  # e.g. "basic", "advanced"
    description: Optional[str] = None

    # --- Embedding config ---
    embedding_provider: str = Field(default="sentence-transformers")
    # Options: sentence-transformers | openai | cohere
    embedding_model: str = Field(default="all-MiniLM-L6-v2")
    embedding_api_key: Optional[str] = None  # for hosted embedding providers

    # --- Retriever config ---
    retriever: str = Field(default="chroma")
    top_k: int = Field(default=5)

    # --- LLM config ---
    llm_provider: str = Field(default="ollama")
    # Options: ollama | openai | anthropic | groq
    llm_model: str = Field(default="llama3")
    llm_api_key: Optional[str] = None  # stored for hosted providers
    llm_base_url: Optional[str] = None  # for ollama: http://localhost:11434
    llm_temperature: float = Field(default=0.2)
    llm_max_tokens: int = Field(default=1024)

    # --- Prompt config ---
    system_prompt: Optional[str] = Field(
        default=(
            "You are a helpful assistant. Answer the user's question based only on the "
            "provided context. If the context does not contain enough information, say so."
        )
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
