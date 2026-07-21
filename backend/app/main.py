"""Blinkit Product Discovery Engine — FastAPI application."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import evidence, insights, interview, opportunities, overview, reports, segments, themes
from app.services.data_loader import load_all, reload_data

app = FastAPI(
    title="Blinkit Product Discovery Engine",
    description=(
        "Internal PM research platform for Blinkit Growth. "
        "Discovers user problems and product opportunities from public feedback. "
        "Does not recommend features."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(overview.router)
app.include_router(themes.router)
app.include_router(insights.router)
app.include_router(segments.router)
app.include_router(opportunities.router)
app.include_router(evidence.router)
app.include_router(interview.router)
app.include_router(reports.router)


@app.get("/api/health")
def health():
    data = load_all()
    return {
        "status": "ok",
        "reviews_loaded": len(data.get("reviews") or []),
        "themes_loaded": len(data.get("themes") or []),
    }


@app.post("/api/reload")
def reload_artifacts():
    data = reload_data()
    return {"status": "reloaded", "reviews": len(data.get("reviews") or [])}


# Optional: serve built frontend in production
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/")
    def spa_index():
        return FileResponse(FRONTEND_DIST / "index.html")

    @app.get("/{full_path:path}")
    def spa_fallback(full_path: str):
        candidate = FRONTEND_DIST / full_path
        if candidate.exists() and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
