from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import documents, health, upload
from app.config import CORS_ORIGINS

app = FastAPI(
    title="Multi-Format Document Loader",
    description="Upload and parse PDF, DOCX, TXT, and Markdown documents with format-specific parsing and chunking.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(health.router, prefix="/api")


@app.get("/")
async def root():
    return {
        "name": "Multi-Format Document Loader",
        "version": "1.0.0",
        "docs": "/docs",
        "supported_formats": ["pdf", "docx", "txt", "md"],
    }
