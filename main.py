from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from db.init_db import init_db
from routes import auth, api_keys, packs, documents, query

app = FastAPI(
    title=settings.APP_NAME,
    description="RAG-as-a-Service API — upload documents, configure LLM packs, and query.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(auth.router, prefix="/v1")
app.include_router(api_keys.router, prefix="/v1")
app.include_router(packs.router, prefix="/v1")
app.include_router(documents.router, prefix="/v1")
app.include_router(query.router, prefix="/v1")


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.APP_NAME}
