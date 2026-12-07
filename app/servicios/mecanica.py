"""Reglas de negocio para la mecánica Memoria de parejas."""

from sqlmodel import Session, select

from app.modelos import FalloPareja, Pregunta


def fallos_de(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Devuelve los fallos acumulados por un niño en una pareja."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    return registro.fallos if registro is not None else 0


def registrar_fallo(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Incrementa y persiste el contador de fallos de una pareja."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    if registro is None:
        registro = FalloPareja(
            nino_id=nino_id,
            pregunta_id=pregunta_id,
            fallos=1,
        )
    else:
        registro.fallos += 1

    sesion.add(registro)
    sesion.commit()
    sesion.refresh(registro)
    return registro.fallos


def registrar_acierto_primer_intento(
    sesion: Session, nino_id: int, pregunta_id: int
) -> int:
    """Resta un fallo acumulado, sin permitir que el contador sea negativo."""
    registro = sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()
    if registro is None:
        return 0

    registro.fallos = max(0, registro.fallos - 1)
    sesion.add(registro)
    sesion.commit()
    sesion.refresh(registro)
    return registro.fallos


def seleccionar_parejas(
    sesion: Session, nino_id: int, actividad_id: int
) -> list[int]:
    """Devuelve las preguntas base y hasta tres repeticiones priorizadas."""
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad_id)
        .order_by(Pregunta.id)
    ).all()
    ids_base = [pregunta.id for pregunta in preguntas if pregunta.id is not None]
    if not ids_base:
        return []

    repeticiones = sesion.exec(
        select(Pregunta.id)
        .join(FalloPareja, FalloPareja.pregunta_id == Pregunta.id)
        .where(
            Pregunta.actividad_id == actividad_id,
            FalloPareja.nino_id == nino_id,
            FalloPareja.fallos > 0,
        )
        .order_by(FalloPareja.fallos.desc(), Pregunta.id)
        .limit(3)
    ).all()
    return ids_base + [pregunta_id for pregunta_id in repeticiones if pregunta_id is not None]


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Mantiene el punto de extensión definido por el contrato."""
    return None


def progreso(sesion: Session, nino_id: int) -> dict[str, dict[str, int]]:
    """Devuelve los contadores positivos del niño, indexados por pregunta."""
    registros = sesion.exec(
        select(FalloPareja)
        .where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.fallos > 0,
        )
        .order_by(FalloPareja.pregunta_id)
    ).all()
    return {
        "fallos": {
            str(registro.pregunta_id): registro.fallos for registro in registros
        }
    }
