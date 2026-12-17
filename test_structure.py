"""Pruebas del cambio de estructura, sin conexión a Atlas."""
import json
import logging

import mongomock
from fastapi.testclient import TestClient

from app.factory import create_app
from app.logging_config import EventFormatter, configure_logging
from app.repository import MongoStore


def test_apps_have_independent_repositories():
    first = MongoStore(mongomock.MongoClient(tz_aware=True), "test", "mesas_a", "reservas_a")
    second = MongoStore(mongomock.MongoClient(tz_aware=True), "test", "mesas_b", "reservas_b")
    a, b = create_app(lambda: first), create_app(lambda: second)
    with TestClient(a) as ca, TestClient(b) as cb:
        assert ca.get("/mesas").status_code == 200
        assert cb.get("/mesas").status_code == 200
        assert a.state.servicio.repository is first
        assert b.state.servicio.repository is second
        first.mesas.collection.insert_one({"_id": 1, "numero": 1, "nombre": "Terraza", "capacidad": 2})
        assert second.mesas.get(1) is None


def test_json_formatter_only_exports_allowed_fields():
    record = logging.LogRecord("reservas", logging.INFO, "", 0, "reservation_created", (), None)
    record.operation, record.result = "create", "accepted"
    record.password = "dato-que-no-debe-salir"
    output = EventFormatter().format(record)
    assert json.loads(output) == {
        "level": "INFO",
        "event": "reservation_created",
        "operation": "create",
        "result": "accepted",
    }
    assert record.password not in output


def test_repeated_setup_does_not_duplicate_handlers():
    configure_logging()
    count = len(logging.getLogger("reservas").handlers)
    configure_logging()
    assert len(logging.getLogger("reservas").handlers) == count
