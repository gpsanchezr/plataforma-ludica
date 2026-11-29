"""Operaciones de persistencia para las actividades y sus preguntas."""

from sqlmodel import Session, select

from app.modelos import Actividad, Pregunta


def _representar_actividad(
    actividad: Actividad, preguntas: list[Pregunta]
) -> dict[str, object]:
    return {
        "id": actividad.id,
        "titulo": actividad.titulo,
        "descripcion": actividad.descripcion,
        "orden": actividad.orden,
        "preguntas": [
            {
                "id": pregunta.id,
                "enunciado": pregunta.enunciado,
                "opciones": pregunta.opciones,
                "respuesta_correcta": pregunta.respuesta_correcta,
            }
            for pregunta in preguntas
        ],
    }


def _obtener_preguntas(sesion: Session, actividad_id: int) -> list[Pregunta]:
    return list(
        sesion.exec(
            select(Pregunta)
            .where(Pregunta.actividad_id == actividad_id)
            .order_by(Pregunta.id)
        ).all()
    )


def listar_actividades(
    sesion: Session, buscar: str | None = None
) -> list[dict[str, object]]:
    termino = buscar.strip().casefold() if buscar is not None else ""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    resultados = []

    for actividad in actividades:
        if actividad.id is None:
            continue

        preguntas = _obtener_preguntas(sesion, actividad.id)
        if termino and not (
            termino in actividad.titulo.casefold()
            or termino in actividad.descripcion.casefold()
            or any(termino in pregunta.enunciado.casefold() for pregunta in preguntas)
        ):
            continue

        resultados.append(_representar_actividad(actividad, preguntas))

    return resultados


def obtener_actividad(
    sesion: Session, actividad_id: int
) -> dict[str, object] | None:
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None or actividad.id is None:
        return None
    return _representar_actividad(actividad, _obtener_preguntas(sesion, actividad.id))


def crear_actividad(
    sesion: Session,
    titulo: str,
    descripcion: str,
    orden: int,
    preguntas: list[dict[str, object]],
) -> dict[str, object]:
    actividad = Actividad(titulo=titulo, descripcion=descripcion, orden=orden)
    sesion.add(actividad)
    sesion.flush()

    for datos_pregunta in preguntas:
        sesion.add(
            Pregunta.model_validate(
                {**datos_pregunta, "actividad_id": actividad.id}
            )
        )

    sesion.commit()
    sesion.refresh(actividad)
    return _representar_actividad(actividad, _obtener_preguntas(sesion, actividad.id))


def actualizar_actividad(
    sesion: Session,
    actividad_id: int,
    titulo: str,
    descripcion: str,
    orden: int,
    preguntas: list[dict[str, object]],
) -> dict[str, object] | None:
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None or actividad.id is None:
        return None

    for pregunta in _obtener_preguntas(sesion, actividad.id):
        sesion.delete(pregunta)

    actividad.titulo = titulo
    actividad.descripcion = descripcion
    actividad.orden = orden
    for datos_pregunta in preguntas:
        sesion.add(
            Pregunta.model_validate(
                {**datos_pregunta, "actividad_id": actividad.id}
            )
        )

    sesion.commit()
    sesion.refresh(actividad)
    return _representar_actividad(actividad, _obtener_preguntas(sesion, actividad.id))


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None or actividad.id is None:
        return False

    for pregunta in _obtener_preguntas(sesion, actividad.id):
        sesion.delete(pregunta)
    sesion.delete(actividad)
    sesion.commit()
    return True
