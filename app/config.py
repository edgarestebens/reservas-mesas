"""Configuración local. Atlas y colecciones de práctica, sin secretos de acceso.

En Railway se configuran en Variables; localmente se leen desde .env.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=False)

MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DB = os.getenv("MONGODB_DB", "mesasrestaurante").strip()
MONGODB_COLLECTION_MESAS = os.getenv("MONGODB_COLLECTION_MESAS", "mesas").strip()
MONGODB_COLLECTION_RESERVAS = os.getenv("MONGODB_COLLECTION_RESERVAS", "reservas").strip()

# Cambia el detalle operativo sin editar las reglas de negocio.
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
if LOG_LEVEL not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
    raise ValueError("LOG_LEVEL debe ser DEBUG, INFO, WARNING, ERROR o CRITICAL")
