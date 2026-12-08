"""Rutas de ingreso y salida del docente."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente
from app.rutas.dependencias import docente_actual
from app.servicios.docentes import autenticar

router = APIRouter(prefix="/api/docente", tags=["Docente"])


class DocenteEntrada(BaseModel):
    usuario: str
    contrasena: str


class DocenteRespuesta(BaseModel):
    usuario: str


@router.post("/ingreso", response_model=DocenteRespuesta)
def ingresar(
    datos: DocenteEntrada,
    request: Request,
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> dict[str, str]:
    docente = autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )

    request.session["docente_id"] = docente.id
    return {"usuario": docente.usuario}


@router.post("/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/estado", response_model=DocenteRespuesta)
def estado(docente: Annotated[Docente, Depends(docente_actual)]) -> dict[str, str]:
    return {"usuario": docente.usuario}
