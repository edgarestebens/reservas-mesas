"""Rutas HTTP para mesas y reservas."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from .dependencies import get_service
from .schemas import MesaCreate, MesaOut, MesaUpdate, ReservaCreate, ReservaOut, ReservaUpdate
from .service import (
    MesaConReservas,
    MesaNoEncontrada,
    MesaYaExiste,
    ReglaIncumplida,
    ReservaConflicto,
    ReservaNoEncontrada,
    Servicio,
)

router = APIRouter()


# Traduce reglas del dominio al lenguaje que entiende el cliente HTTP.
def raise_http_error(error: Exception) -> None:
    if isinstance(error, MesaNoEncontrada):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mesa no encontrada")
    if isinstance(error, ReservaNoEncontrada):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reserva no encontrada")
    if isinstance(error, MesaYaExiste):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una mesa con ese número")
    if isinstance(error, MesaConReservas):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar una mesa con reservas",
        )
    if isinstance(error, ReservaConflicto):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El intervalo se cruza con otra reserva",
        )
    if isinstance(error, ReglaIncumplida):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error))
    raise error


@router.get("/mesas", response_model=list[MesaOut], tags=["mesas"])
def listar_mesas(service: Servicio = Depends(get_service)):
    return service.listar_mesas()


@router.get("/mesas/{numero}", response_model=MesaOut, tags=["mesas"])
def obtener_mesa(numero: int, service: Servicio = Depends(get_service)):
    try:
        return service.obtener_mesa(numero)
    except MesaNoEncontrada as error:
        raise_http_error(error)


@router.post("/mesas", response_model=MesaOut, status_code=status.HTTP_201_CREATED, tags=["mesas"])
def crear_mesa(data: MesaCreate, service: Servicio = Depends(get_service)):
    try:
        return service.crear_mesa(data)
    except MesaYaExiste as error:
        raise_http_error(error)


@router.put("/mesas/{numero}", response_model=MesaOut, tags=["mesas"])
def actualizar_mesa(numero: int, data: MesaUpdate, service: Servicio = Depends(get_service)):
    try:
        return service.actualizar_mesa(numero, data)
    except (MesaNoEncontrada, ReglaIncumplida) as error:
        raise_http_error(error)


@router.delete("/mesas/{numero}", status_code=status.HTTP_204_NO_CONTENT, tags=["mesas"])
def eliminar_mesa(numero: int, service: Servicio = Depends(get_service)):
    try:
        service.eliminar_mesa(numero)
    except (MesaNoEncontrada, MesaConReservas) as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reservas", response_model=list[ReservaOut], tags=["reservas"])
def listar_reservas(service: Servicio = Depends(get_service)):
    return service.listar_reservas()


@router.get("/reservas/{reserva_id}", response_model=ReservaOut, tags=["reservas"])
def obtener_reserva(reserva_id: str, service: Servicio = Depends(get_service)):
    try:
        return service.obtener_reserva(reserva_id)
    except ReservaNoEncontrada as error:
        raise_http_error(error)


@router.post("/reservas", response_model=ReservaOut, status_code=status.HTTP_201_CREATED, tags=["reservas"])
def crear_reserva(data: ReservaCreate, service: Servicio = Depends(get_service)):
    try:
        return service.crear_reserva(data)
    except (MesaNoEncontrada, ReservaConflicto, ReglaIncumplida) as error:
        raise_http_error(error)


@router.put("/reservas/{reserva_id}", response_model=ReservaOut, tags=["reservas"])
def actualizar_reserva(reserva_id: str, data: ReservaUpdate, service: Servicio = Depends(get_service)):
    try:
        return service.actualizar_reserva(reserva_id, data)
    except (ReservaNoEncontrada, MesaNoEncontrada, ReservaConflicto, ReglaIncumplida) as error:
        raise_http_error(error)


@router.delete("/reservas/{reserva_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["reservas"])
def eliminar_reserva(reserva_id: str, service: Servicio = Depends(get_service)):
    try:
        service.eliminar_reserva(reserva_id)
    except ReservaNoEncontrada as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
