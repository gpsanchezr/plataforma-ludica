"""Endpoints de la API para jugar y registrar intentos."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego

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
