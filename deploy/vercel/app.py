"""Vercel's single FastAPI entrypoint; also runnable with local Uvicorn."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from phishguard.hosting.app import create_app  # noqa: E402

app = create_app(ROOT)
