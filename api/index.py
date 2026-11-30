"""Vercel Python function: serves the FastAPI backend in backend/server.py.

vercel.json rewrites every /api/* request here; FastAPI still sees the original path
(/api/content, /api/auth/login, ...) and routes it as usual.
"""
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from server import app  # noqa: E402,F401
