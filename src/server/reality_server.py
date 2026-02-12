"""
REALITY SERVER - FASTAPI (Phase 5)
Entry-point del servidor HTTP.

IDIOMA: ESPAÑOL (Documentación, Logs, Comentarios).
"""

import logging
from fastapi import FastAPI

# Logging base
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

app = FastAPI(
    title="Reality Engine",
    version="0.1.0",
)

from src.server.routes_v1 import router as router_v1
app.include_router(router_v1)

@app.get("/health")
def health():
    return {"status": "ok", "service": "reality_engine"}
