"""
Vercel serverless entrypoint wrapping the FastAPI app.

Deploy note: processed JSON artifacts under backend/data/processed must be
committed (or regenerated in CI) so the API can serve the research corpus.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from mangum import Mangum  # noqa: E402

from app.main import app  # noqa: E402

handler = Mangum(app)
