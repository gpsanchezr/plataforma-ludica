"""Endpoints de la API para la entrada y sesión del niño."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import ninos

Avatar = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]

router = APIRouter(tags=["Niños"])


class IngresoNino(BaseModel):
    codigo: str
    nino_id: int
    avatar: Avatar


class NinoRespuesta(BaseModel):
    id: int
    alias: str
    avatar: str


@router.get("/api/clases/{codigo}/ninos", response_model=list[NinoRespuesta])
def listar_ninos(
    codigo: str, sesion: SesionDep
) -> list[dict[str, int | str]]:
    resultado = ninos.listar_ninos_de_clase(sesion, codigo)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada.",
        )
    return resultado


@router.post("/api/ingreso", response_model=NinoRespuesta)
def ingresar(
    datos: IngresoNino,
    request: Request,
    sesion: SesionDep,
) -> dict[str, int | str]:
    resultado = ninos.ingresar_nino(
        sesion, datos.codigo, datos.nino_id, datos.avatar
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase o niño no encontrado.",
        )

    request.session["nino_id"] = resultado["id"]
    return resultado


@router.get("/api/yo", response_model=NinoRespuesta)
def obtener_nino_actual(
    nino: Annotated[Nino, Depends(nino_actual)],
) -> Nino:
    return nino


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
