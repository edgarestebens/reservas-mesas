import mongomock
import pytest
from fastapi.testclient import TestClient

from app.factory import create_app
from app.repository import MongoStore


@pytest.fixture
def mesa_body():
    return {"numero": 4, "nombre": "Terraza", "capacidad": 4}


@pytest.fixture
def reserva_body():
    return {
        "numero_mesa": 4,
        "cliente": "Ana Ruiz",
        "comensales": 4,
        "inicio": "2026-12-18T19:00:00-05:00",
        "fin": "2026-12-18T21:00:00-05:00",
    }


@pytest.fixture
def reserva_cruce():
    return {
        "numero_mesa": 4,
        "cliente": "Luis Mora",
        "comensales": 2,
        "inicio": "2026-12-18T20:00:00-05:00",
        "fin": "2026-12-18T22:00:00-05:00",
    }


@pytest.fixture
def reserva_contigua():
    return {
        "numero_mesa": 4,
        "cliente": "Luis Mora",
        "comensales": 2,
        "inicio": "2026-12-18T21:00:00-05:00",
        "fin": "2026-12-18T23:00:00-05:00",
    }


@pytest.fixture
def reserva_capacidad():
    return {
        "numero_mesa": 4,
        "cliente": "Ana Ruiz",
        "comensales": 5,
        "inicio": "2026-12-18T19:00:00-05:00",
        "fin": "2026-12-18T21:00:00-05:00",
    }


@pytest.fixture
def store():
    client = mongomock.MongoClient(tz_aware=True)
    return MongoStore(client, "prueba", "mesas", "reservas")


@pytest.fixture
def client(store):
    with TestClient(create_app(lambda: store)) as api:
        yield api
