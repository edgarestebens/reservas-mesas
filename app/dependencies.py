"""Obtiene el servicio de esta instancia de aplicación, sin un global compartido."""
from fastapi import Request
from .service import Servicio


def get_service(request: Request) -> Servicio:
    # Request.app identifica qué aplicación está atendiendo la solicitud.
    return request.app.state.servicio
