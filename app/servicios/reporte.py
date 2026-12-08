"""Consultas agregadas del progreso de los niños."""

from typing import TypedDict

from sqlalchemy import func
from sqlmodel import Session, select

from app.modelos import FalloPareja, Intento, Nino


class FilaReporte(TypedDict):
    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int
    parejas_con_fallos: int


def obtener_reporte(
    sesion: Session, alias: str | None = None
) -> list[FilaReporte]:
    """Devuelve métricas agregadas por niño, incluso si no tiene intentos."""
    consulta = (
        select(
            Nino.id,
            Nino.alias,
            Nino.avatar,
            func.count(Intento.id).label("intentos"),
            func.count(func.distinct(Intento.actividad_id)).label(
                "actividades_completadas"
            ),
            func.coalesce(func.sum(Intento.duracion_segundos), 0).label(
                "tiempo_juego_segundos"
            ),
            (
                select(func.count(FalloPareja.id))
                .where(
                    FalloPareja.nino_id == Nino.id,
                    FalloPareja.fallos > 0,
                )
                .correlate(Nino)
                .scalar_subquery()
            ).label("parejas_con_fallos"),
        )
        .outerjoin(Intento, Intento.nino_id == Nino.id)
        .group_by(Nino.id, Nino.alias, Nino.avatar)
        .order_by(Nino.id)
    )
    termino = alias.strip().casefold() if alias and alias.strip() else None
    filas: list[FilaReporte] = []
    for (
        nino_id,
        nombre,
        avatar,
        intentos,
        actividades,
        segundos,
        parejas_con_fallos,
    ) in sesion.exec(consulta).all():
        if termino is not None and termino not in nombre.casefold():
            continue
        if nino_id is None:
            continue
        filas.append(
            {
                "nino_id": nino_id,
                "alias": nombre,
                "avatar": avatar,
                "intentos": intentos,
                "actividades_completadas": actividades,
                "tiempo_juego_segundos": segundos,
                "parejas_con_fallos": parejas_con_fallos,
            }
        )
    return filas
