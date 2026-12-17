"""Reglas de mesas y reservas, independientes de FastAPI."""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from pymongo.errors import DuplicateKeyError

from .schemas import MesaCreate, MesaUpdate, ReservaCreate, ReservaUpdate

logger = logging.getLogger("reservas.service")


class ReglaIncumplida(Exception):
    """La entrada no permite realizar la operación del negocio."""


class MesaYaExiste(Exception):
    pass


class MesaNoEncontrada(Exception):
    pass


class MesaConReservas(Exception):
    pass


class ReservaNoEncontrada(Exception):
    pass


class ReservaConflicto(Exception):
    pass


class Servicio:
    def __init__(self, repository):
        self.repository = repository
        self.mesas = repository.mesas
        self.reservas = repository.reservas

    def listar_mesas(self):
        return self.mesas.list_all()

    def obtener_mesa(self, numero: int):
        mesa = self.mesas.get(numero)
        if mesa is None:
            raise MesaNoEncontrada(numero)
        return mesa

    def crear_mesa(self, data: MesaCreate):
        if self.mesas.get(data.numero) is not None:
            logger.warning("mesa_conflict", extra={"operation": "create", "result": "rejected"})
            raise MesaYaExiste(data.numero)
        mesa = data.model_dump()
        mesa["fecha_creada"] = datetime.now(timezone.utc)
        try:
            saved = self.mesas.insert(mesa)
        except DuplicateKeyError as error:
            logger.warning("mesa_conflict", extra={"operation": "create", "result": "rejected"})
            raise MesaYaExiste(data.numero) from error
        logger.info("mesa_created", extra={"operation": "create", "result": "accepted"})
        return saved

    def actualizar_mesa(self, numero: int, data: MesaUpdate):
        self.obtener_mesa(numero)
        existentes = self.reservas.list_by_mesa(numero)
        if any(reserva["comensales"] > data.capacidad for reserva in existentes):
            raise ReglaIncumplida(
                "La capacidad no puede quedar por debajo de los comensales de una reserva existente"
            )
        updated = self.mesas.update(numero, {"nombre": data.nombre, "capacidad": data.capacidad})
        if updated is None:
            raise MesaNoEncontrada(numero)
        return updated

    def eliminar_mesa(self, numero: int) -> None:
        self.obtener_mesa(numero)
        if self.reservas.list_by_mesa(numero):
            raise MesaConReservas(numero)
        if not self.mesas.delete(numero):
            raise MesaNoEncontrada(numero)

    def listar_reservas(self):
        return self.reservas.list_all()

    def obtener_reserva(self, reserva_id: str):
        reserva = self.reservas.get(reserva_id)
        if reserva is None:
            raise ReservaNoEncontrada(reserva_id)
        return reserva

    def crear_reserva(self, data: ReservaCreate):
        self._validar_reserva(data)
        reserva = data.model_dump()
        reserva["id"] = str(uuid4())
        saved = self.reservas.insert(reserva)
        logger.info("reservation_created", extra={"operation": "create", "result": "accepted"})
        return saved

    def actualizar_reserva(self, reserva_id: str, data: ReservaUpdate):
        self.obtener_reserva(reserva_id)
        self._validar_reserva(data, exclude_id=reserva_id)
        updated = self.reservas.replace(reserva_id, data.model_dump())
        if updated is None:
            raise ReservaNoEncontrada(reserva_id)
        return updated

    def eliminar_reserva(self, reserva_id: str) -> None:
        if not self.reservas.delete(reserva_id):
            raise ReservaNoEncontrada(reserva_id)

    def _validar_reserva(self, data: ReservaCreate | ReservaUpdate, exclude_id: str | None = None) -> None:
        mesa = self.mesas.get(data.numero_mesa)
        if mesa is None:
            raise MesaNoEncontrada(data.numero_mesa)
        if data.comensales > mesa["capacidad"]:
            raise ReglaIncumplida("Los comensales no pueden superar la capacidad de la mesa")
        if self.reservas.has_overlap(data.numero_mesa, data.inicio, data.fin, exclude_id=exclude_id):
            logger.warning("reservation_conflict", extra={"operation": "availability", "result": "rejected"})
            raise ReservaConflicto(data.numero_mesa)
