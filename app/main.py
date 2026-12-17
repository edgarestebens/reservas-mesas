"""Punto de entrada de Uvicorn: python -m uvicorn app.main:app --reload."""
from .factory import create_app

app = create_app()
