from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response

from app.routes.chat import router as chat_router
from app.routes.ingest_pdf import router as ingest_pdf_router
from app.routes.ingest_sql import router as ingest_sql_router
from app.routes.ingest_api import router as ingest_api_router
from app.routes.voice import router as voice_router
from app.core.logger import configure_logging
from app.middleware.log_context import LogContextMiddleware
from app.config import MEDIA_DIR

load_dotenv()
configure_logging()

class CachedStaticFiles(StaticFiles):
    def file_response(self, *args, **kwargs):
        resp = super().file_response(*args, **kwargs)
        resp.headers["Cache-Control"] = "public, max-age=86400, immutable"
        return resp

def create_app() -> FastAPI:
    app = FastAPI(
        title="Jarvis Chatbot V2",
        version="2.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # tighten in prod
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # request context in logs
    app.add_middleware(LogContextMiddleware)

    # Serve /media/*
    app.mount("/media", CachedStaticFiles(directory=str(MEDIA_DIR)), name="media")

    # Routes
    app.include_router(chat_router,       prefix="/chat",   tags=["chat"])
    app.include_router(voice_router, tags=["voice"])
    app.include_router(ingest_pdf_router, prefix="/ingest", tags=["ingest"])
    app.include_router(ingest_sql_router, prefix="/ingest", tags=["ingest"])
    app.include_router(ingest_api_router, prefix="/ingest", tags=["ingest"])

    @app.get("/", tags=["health"])
    async def root():
        return {"status": "Jarvis Chatbot V2 is Live"}

    # quiet /favicon.ico 404s
    @app.get("/favicon.ico")
    async def favicon():
        data = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\x0cIDATx\xda\x63\x60"
            b"\x00\x00\x00\x02\x00\x01\xe2!\xbc3\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        return Response(content=data, media_type="image/png")

    return app

app = create_app()
