"""Reglas de consulta, evaluación y registro de partidas."""

from datetime import datetime

from sqlmodel import Session, select

from app.modelos import Actividad, Intento, Pregunta
from app.servicios.fechas import obtener_fecha_actual_colombia


def obtener_actividad_para_jugar(
    sesion: Session, actividad_id: int
) -> dict[str, object] | None:
    """Devuelve preguntas jugables sin exponer sus respuestas correctas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None or actividad.id is None:
        return None

    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad_id)
        .order_by(Pregunta.id)
    ).all()
    return {
        "titulo": actividad.titulo,
        "preguntas": [
            {
                "id": pregunta.id,
                "enunciado": pregunta.enunciado,
                "opciones": pregunta.opciones,
            }
            for pregunta in preguntas
            if pregunta.id is not None
        ],
    }


def evaluar_respuesta(
    sesion: Session, actividad_id: int, pregunta_id: int, respuesta: str
) -> dict[str, bool | str] | None:
    """Evalúa una respuesta solo si la pregunta pertenece a la actividad."""
    actividad = sesion.get(Actividad, actividad_id)
    pregunta = sesion.get(Pregunta, pregunta_id)
    if (
        actividad is None
        or pregunta is None
        or pregunta.actividad_id != actividad_id
    ):
        return None

    return {
        "correcta": respuesta == pregunta.respuesta_correcta,
        "respuesta_correcta": pregunta.respuesta_correcta,
    }


def registrar_intento(
    sesion: Session,
    nino_id: int,
    actividad_id: int,
    aciertos: int,
    total: int,
    duracion_segundos: int,
) -> dict[str, int | float | datetime] | None:
    """Valida y persiste un intento asociado al niño y actividad."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    if total <= 0:
        raise ValueError("El total debe ser mayor que cero.")
    if aciertos < 0 or aciertos > total:
        raise ValueError("Los aciertos deben estar entre cero y el total.")
    if duracion_segundos < 0:
        raise ValueError("La duración no puede ser negativa.")

    intento = Intento(
        nino_id=nino_id,
        actividad_id=actividad_id,
        aciertos=aciertos,
        total=total,
        duracion_segundos=duracion_segundos,
        fecha=obtener_fecha_actual_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    return {
        "id": intento.id,
        "nino_id": intento.nino_id,
        "actividad_id": intento.actividad_id,
        "aciertos": intento.aciertos,
        "total": intento.total,
        "duracion_segundos": intento.duracion_segundos,
        "fecha": intento.fecha,
        "porcentaje": intento.aciertos / intento.total * 100,
    }
