"""Ensambla HTTP, reglas y persistencia. Crear la app no abre la base de datos."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from . import config
from .logging_config import configure_logging
from .repository import MongoStore
from .routes import router
from .service import Servicio


def make_repository() -> MongoStore:
    if not config.MONGODB_URI:
        raise RuntimeError("Configura MONGODB_URI en .env o en las Variables del servicio")
    client = MongoClient(config.MONGODB_URI, tz_aware=True, serverSelectionTimeoutMS=3000)
    return MongoStore(
        client,
        config.MONGODB_DB,
        config.MONGODB_COLLECTION_MESAS,
        config.MONGODB_COLLECTION_RESERVAS,
    )


def create_app(repository_factory=None) -> FastAPI:
    # El valor por defecto usa Atlas. Las pruebas entregan una fábrica simulada.
    # No usamos una instancia única global: cada app tendrá su propio servicio.
    if repository_factory is None:
        repository_factory = make_repository
    configure_logging(config.LOG_LEVEL)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Se conecta una vez al iniciar; las rutas reutilizan el servicio.
        repository = None
        try:
            repository = repository_factory()
            repository.ping()  # Crear MongoClient por sí solo no comprueba conexión.
        except (PyMongoError, ValueError, RuntimeError):
            if repository is not None:
                repository.client.close()
            # No mostrar la excepción original: puede contener datos de conexión.
            raise RuntimeError(
                "No se pudo iniciar MongoDB. Revisa MONGODB_URI, "
                "usuario, contraseña, permisos, IP autorizada y red. "
                "Consulta README.md; no compartas la URI."
            ) from None
        app.state.servicio = Servicio(repository)
        try:
            yield
        finally:
            repository.client.close()

    application = FastAPI(
        title="Reservas de mesas",
        version="0.3.0",
        lifespan=lifespan,
        description="Mismo contrato, responsabilidades separadas.",
    )
    application.include_router(router)
    return application
