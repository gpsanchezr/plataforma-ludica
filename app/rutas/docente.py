"""Rutas de ingreso y salida del docente."""

import csv
import io
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente
from app.rutas.dependencias import SesionDep, docente_actual
from app.servicios.docentes import autenticar
from app.servicios.reporte import obtener_reporte

router = APIRouter(prefix="/api/docente", tags=["Docente"])
router_reporte = APIRouter(prefix="/api", tags=["Reporte"])
router_paginas = APIRouter()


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


@router_reporte.get("/reporte")
def consultar_reporte(
    sesion: SesionDep,
    docente: Annotated[Docente, Depends(docente_actual)],
    alias: str | None = None,
) -> list[dict[str, int | str]]:
    return obtener_reporte(sesion, alias)


@router_paginas.get("/docente/reporte.csv")
def descargar_reporte_csv(
    sesion: SesionDep,
    docente: Annotated[Docente, Depends(docente_actual)],
    alias: str | None = None,
) -> Response:
    filas = obtener_reporte(sesion, alias)
    contenido = io.StringIO(newline="")
    escritor = csv.writer(contenido)
    escritor.writerow(
        [
            "alias",
            "intentos",
            "actividades_completadas",
            "tiempo_minutos",
            "parejas_con_fallos",
        ]
    )
    for fila in filas:
        escritor.writerow(
            [
                fila["alias"],
                fila["intentos"],
                fila["actividades_completadas"],
                f'{fila["tiempo_juego_segundos"] / 60:.1f}',
                fila["parejas_con_fallos"],
            ]
        )
    return Response(
        content=contenido.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="reporte.csv"'},
    )


@router_paginas.post("/docente/salir")
def salir_pagina(request: Request) -> RedirectResponse:
    request.session.pop("docente_id", None)
    return RedirectResponse(
        "/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
    )
