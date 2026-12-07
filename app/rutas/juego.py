"""Endpoints de la API para jugar y registrar intentos."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import select

from app.modelos import Actividad, Nino, Pregunta
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego, mecanica

router = APIRouter(tags=["Juego"])


class PreguntaParaJugar(BaseModel):
    id: int
    enunciado: str
    opciones: list[str]


class ActividadParaJugar(BaseModel):
    titulo: str
    preguntas: list[PreguntaParaJugar]


class RespuestaEntrada(BaseModel):
    pregunta_id: int
    respuesta: str


class IntentoEntrada(BaseModel):
    actividad_id: int
    aciertos: int
    total: int
    duracion_segundos: int


class IntentoRespuesta(BaseModel):
    id: int
    nino_id: int
    actividad_id: int
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime
    porcentaje: float


class ResultadoMemoriaEntrada(BaseModel):
    pregunta_id: int
    primer_intento: bool


class ResultadoMemoriaRespuesta(BaseModel):
    pregunta_id: int
    fallos: int


class ParejaTablero(BaseModel):
    pregunta_id: int
    enunciado: str
    respuesta: str


class TableroMemoriaRespuesta(BaseModel):
    parejas: list[ParejaTablero]


@router.get(
    "/api/actividades/{actividad_id}/jugar",
    response_model=ActividadParaJugar,
)
def obtener_preguntas(
    actividad_id: int,
    sesion: SesionDep,
    _: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, object]:
    actividad = juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.get(
    "/api/actividades/{actividad_id}/tablero",
    response_model=TableroMemoriaRespuesta,
)
def obtener_tablero_memoria(
    actividad_id: int,
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, list[dict[str, int | str]]]:
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )

    pregunta_ids = mecanica.seleccionar_parejas(sesion, nino.id, actividad_id)
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.id.in_(pregunta_ids))
    ).all()
    preguntas_por_id = {
        pregunta.id: pregunta for pregunta in preguntas if pregunta.id is not None
    }

    parejas = []
    for pregunta_id in pregunta_ids:
        pregunta = preguntas_por_id.get(pregunta_id)
        if pregunta is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pregunta del tablero no encontrada.",
            )
        parejas.append(
            {
                "pregunta_id": pregunta_id,
                "enunciado": pregunta.enunciado,
                "respuesta": pregunta.respuesta_correcta,
            }
        )
    return {"parejas": parejas}


@router.post(
    "/api/memoria/resultado",
    response_model=ResultadoMemoriaRespuesta,
)
def registrar_resultado_memoria(
    datos: ResultadoMemoriaEntrada,
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, int]:
    if sesion.get(Pregunta, datos.pregunta_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada.",
        )

    if datos.primer_intento:
        fallos = mecanica.registrar_acierto_primer_intento(
            sesion, nino.id, datos.pregunta_id
        )
    else:
        fallos = mecanica.registrar_fallo(sesion, nino.id, datos.pregunta_id)
    return {"pregunta_id": datos.pregunta_id, "fallos": fallos}


@router.get("/api/progreso")
def obtener_progreso_memoria(
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, dict[str, int]]:
    return mecanica.progreso(sesion, nino.id)


@router.post("/api/actividades/{actividad_id}/respuestas")
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaEntrada,
    sesion: SesionDep,
    _: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, bool | str]:
    resultado = juego.evaluar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad o pregunta no encontrada.",
        )
    return resultado


@router.post(
    "/api/intentos",
    response_model=IntentoRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_intento(
    datos: IntentoEntrada,
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, int | float | datetime]:
    try:
        intento = juego.registrar_intento(
            sesion,
            nino.id,
            datos.actividad_id,
            datos.aciertos,
            datos.total,
            datos.duracion_segundos,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error

    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return intento
