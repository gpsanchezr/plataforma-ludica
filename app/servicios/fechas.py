"""Funciones para trabajar con fechas y horas del proyecto."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def obtener_fecha_actual_colombia() -> datetime:
    """Devuelve la hora local de Colombia como fecha sin zona horaria."""
    try:
        zona_colombia = ZoneInfo("America/Bogota")
    except ZoneInfoNotFoundError:
        zona_colombia = timezone(timedelta(hours=-5), name="America/Bogota")
    return datetime.now(zona_colombia).replace(tzinfo=None)
