"""
DECONSTRUCTOR APP — GOLD ARCHITECTURE
Main server entry point. Mounts the deconstructor API router and serves the frontend.
Run: python -m src.deconstructor.app  (or uvicorn src.deconstructor.app:app)
"""

import os
import sys
import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from src.deconstructor.api import router as deconstructor_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("DeconstructorApp")

app = FastAPI(
    title="🔬 Deconstructor — Gold Architecture",
    description="Audio decomposition, deep frequency analysis, and visualization.",
    version="2.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API router
app.include_router(deconstructor_router)

# Serve storage files
os.makedirs("storage/deconstructor", exist_ok=True)
app.mount("/storage", StaticFiles(directory="storage"), name="storage")

# Serve static assets
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main frontend."""
    template_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    with open(template_path, "r") as f:
        return HTMLResponse(content=f.read())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003, reload=False)
