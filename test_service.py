"""Reglas de mesas y reservas con datos ficticios. Memoria, sin Mongo ni Atlas."""
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.repository import MemoryStore
from app.schemas import MesaCreate, MesaUpdate, ReservaCreate
from app.service import (
    MesaConReservas,
    MesaNoEncontrada,
    MesaYaExiste,
    ReglaIncumplida,
    ReservaConflicto,
    Servicio,
)

BOGOTA = timezone(timedelta(hours=-5))


def servicio():
    store = MemoryStore()
    return Servicio(store), store


def mesa_demo():
    return MesaCreate(numero=4, nombre="Terraza", capacidad=4)


def reserva_demo(**cambios):
    datos = {
        "numero_mesa": 4,
        "cliente": "Ana Ruiz",
        "comensales": 4,
        "inicio": datetime(2026, 12, 18, 19, 0, tzinfo=BOGOTA),
        "fin": datetime(2026, 12, 18, 21, 0, tzinfo=BOGOTA),
    }
    datos.update(cambios)
    return ReservaCreate(**datos)


def test_reserva_valida_se_guarda():
    app, store = servicio()
    app.crear_mesa(mesa_demo())
    saved = app.crear_reserva(reserva_demo())

    assert saved["numero_mesa"] == 4
    assert saved["cliente"] == "Ana Ruiz"
    assert saved["comensales"] == 4
    assert "id" in saved
    assert store.reservas.list_all() == [saved]


def test_cruce_se_rechaza_sin_guardar():
    app, store = servicio()
    app.crear_mesa(mesa_demo())
    primera = app.crear_reserva(reserva_demo())

    with pytest.raises(ReservaConflicto):
        app.crear_reserva(
            reserva_demo(
                cliente="Luis Mora",
                inicio=datetime(2026, 12, 18, 20, 0, tzinfo=BOGOTA),
                fin=datetime(2026, 12, 18, 22, 0, tzinfo=BOGOTA),
            )
        )

    assert store.reservas.list_all() == [primera]


def test_capacidad_excedida_se_rechaza_sin_guardar():
    app, store = servicio()
    app.crear_mesa(mesa_demo())

    with pytest.raises(ReglaIncumplida):
        app.crear_reserva(reserva_demo(comensales=5))

    assert store.reservas.list_all() == []


def test_mesa_inexistente_se_rechaza_sin_guardar():
    app, store = servicio()

    with pytest.raises(MesaNoEncontrada):
        app.crear_reserva(reserva_demo())

    assert store.reservas.list_all() == []


def test_reserva_contigua_se_acepta():
    app, store = servicio()
    app.crear_mesa(mesa_demo())
    app.crear_reserva(reserva_demo())
    segunda = app.crear_reserva(
        reserva_demo(
            cliente="Luis Mora",
            inicio=datetime(2026, 12, 18, 21, 0, tzinfo=BOGOTA),
            fin=datetime(2026, 12, 18, 23, 0, tzinfo=BOGOTA),
        )
    )

    assert len(store.reservas.list_all()) == 2
    assert segunda["cliente"] == "Luis Mora"


def test_numero_duplicado_no_altera_la_mesa():
    app, store = servicio()
    primera = app.crear_mesa(mesa_demo())

    with pytest.raises(MesaYaExiste):
        app.crear_mesa(MesaCreate(numero=4, nombre="Salón", capacidad=8))

    assert store.mesas.list_all() == [primera]


def test_no_borra_mesa_con_reservas():
    app, store = servicio()
    mesa = app.crear_mesa(mesa_demo())
    reserva = app.crear_reserva(reserva_demo())

    with pytest.raises(MesaConReservas):
        app.eliminar_mesa(4)

    assert store.mesas.list_all() == [mesa]
    assert store.reservas.list_all() == [reserva]


def test_capacidad_no_baja_de_comensales_existentes():
    app, store = servicio()
    mesa = app.crear_mesa(mesa_demo())
    app.crear_reserva(reserva_demo())

    with pytest.raises(ReglaIncumplida):
        app.actualizar_mesa(4, MesaUpdate(nombre="Terraza", capacidad=2))

    assert store.mesas.get(4)["capacidad"] == mesa["capacidad"]


def test_fechas_sin_zona_horaria_se_rechazan():
    with pytest.raises(ValidationError):
        ReservaCreate(
            numero_mesa=4,
            cliente="Ana Ruiz",
            comensales=2,
            inicio=datetime(2026, 12, 18, 19, 0),
            fin=datetime(2026, 12, 18, 21, 0),
        )
