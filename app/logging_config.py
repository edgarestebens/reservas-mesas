"""Salida JSON pequeña: solo eventos previstos, sin cuerpos ni credenciales."""
import json
import logging


class EventFormatter(logging.Formatter):
    def format(self, record):
        # Lista explícita de campos. Nunca serializar request, data ni exception.
        return json.dumps({
            "level": record.levelname,
            "event": record.getMessage(),
            "operation": getattr(record, "operation", "unknown"),
            "result": getattr(record, "result", "unknown"),
        }, ensure_ascii=False)


def configure_logging(level="INFO"):
    logger = logging.getLogger("reservas")
    # Evita duplicar mensajes cuando las pruebas crean varias aplicaciones.
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(EventFormatter())
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
