"""Endpoints para gestionar las actividades del curso."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field, ValidationInfo, field_validator
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente
from app.rutas.dependencias import docente_actual
from app.servicios import actividades

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


class PreguntaEntrada(BaseModel):
    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @field_validator("respuesta_correcta")
    @classmethod
    def validar_respuesta_correcta(
        cls, respuesta_correcta: str, info: ValidationInfo
    ) -> str:
        if respuesta_correcta not in info.data.get("opciones", []):
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return respuesta_correcta


class ActividadEntrada(BaseModel):
    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, titulo: str) -> str:
        if not titulo.strip():
            raise ValueError("El título no puede estar vacío.")
        return titulo


class PreguntaRespuesta(BaseModel):
    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadRespuesta(BaseModel):
    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaRespuesta]


@router.get("", response_model=list[ActividadRespuesta])
def listar_actividades(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    buscar: str | None = None,
) -> list[dict[str, object]]:
    return actividades.listar_actividades(sesion, buscar)


@router.post(
    "",
    response_model=ActividadRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_actividad(
    datos: ActividadEntrada,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: Annotated[Docente, Depends(docente_actual)],
) -> dict[str, object]:
    return actividades.crear_actividad(
        sesion,
        datos.titulo,
        datos.descripcion,
        datos.orden,
        [pregunta.model_dump() for pregunta in datos.preguntas],
    )


@router.get("/{actividad_id}", response_model=ActividadRespuesta)
def obtener_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> dict[str, object]:
    actividad = actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.put("/{actividad_id}", response_model=ActividadRespuesta)
def actualizar_actividad(
    actividad_id: int,
    datos: ActividadEntrada,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: Annotated[Docente, Depends(docente_actual)],
) -> dict[str, object]:
    actividad = actividades.actualizar_actividad(
        sesion,
        actividad_id,
        datos.titulo,
        datos.descripcion,
        datos.orden,
        [pregunta.model_dump() for pregunta in datos.preguntas],
    )
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    _: Annotated[Docente, Depends(docente_actual)],
) -> Response:
    if not actividades.eliminar_actividad(sesion, actividad_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
