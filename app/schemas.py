"""Modelos de entrada y salida del contrato HTTP."""

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class MesaCreate(BaseModel):
    """Campos que envía el cliente al crear una mesa."""

    model_config = ConfigDict(str_strip_whitespace=True)

    numero: int = Field(ge=1, description="Número de mesa; debe ser único")
    nombre: str = Field(min_length=2, max_length=80, description="Nombre visible de la mesa")
    capacidad: int = Field(ge=1, le=20, description="Cantidad máxima de comensales")


class MesaUpdate(BaseModel):
    """Campos que se pueden cambiar al actualizar una mesa existente."""

    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=2, max_length=80, description="Nombre visible de la mesa")
    capacidad: int = Field(ge=1, le=20, description="Cantidad máxima de comensales")


class MesaOut(BaseModel):
    """Representación pública de una mesa persistida."""

    numero: int
    nombre: str
    capacidad: int
    fecha_creada: datetime


class ReservaFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    numero_mesa: int = Field(ge=1, description="Mesa que se reserva")
    cliente: str = Field(min_length=2, max_length=100)
    comensales: int = Field(ge=1, description="Personas de la reserva")
    inicio: datetime
    fin: datetime

    @field_validator("inicio", "fin")
    @classmethod
    def require_timezone_offset(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La fecha debe incluir zona horaria, por ejemplo -05:00 o Z")
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def inicio_debe_preceder_al_fin(self) -> "ReservaFields":
        if self.inicio >= self.fin:
            raise ValueError("inicio debe ser anterior a fin")
        return self


class ReservaCreate(ReservaFields):
    """Campos que envía el cliente al crear una reserva."""


class ReservaUpdate(ReservaFields):
    """PUT reemplaza todos los campos editables de la reserva."""


class ReservaOut(ReservaFields):
    """Representación pública con el identificador asignado por el servidor."""

    id: str
