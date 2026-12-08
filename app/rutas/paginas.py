"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import select

from app import proyecto
from app.modelos import Actividad, Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import ninos
from app.servicios.reporte import obtener_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrada(
    request: Request, aviso: str | None = None
) -> HTMLResponse:
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"aviso": aviso},
    )


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_ingreso_docente(request: Request) -> HTMLResponse:
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"aviso": None},
    )


@router.get("/docente/reporte", response_class=HTMLResponse, response_model=None)
def pagina_reporte(
    request: Request,
    sesion: SesionDep,
    alias: str | None = None,
) -> HTMLResponse | RedirectResponse:
    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int) or isinstance(docente_id, bool):
        return RedirectResponse(
            "/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
        )

    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
        return RedirectResponse(
            "/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
        )

    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "docente": docente,
            "filas": obtener_reporte(sesion, alias),
            "alias": alias or "",
        },
    )


@router.post("/entrar")
def enviar_codigo(
    codigo: Annotated[str, Form()],
) -> RedirectResponse:
    codigo_normalizado = codigo.strip().upper()
    if not codigo_normalizado:
        return RedirectResponse(
            "/entrar?aviso=Escribe%20el%20c%C3%B3digo%20de%20la%20clase.",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return RedirectResponse(
        f"/entrar/{codigo_normalizado}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_seleccion(
    request: Request, codigo: str, sesion: SesionDep
) -> HTMLResponse:
    codigo_normalizado = codigo.strip().upper()
    lista_ninos = ninos.listar_ninos_de_clase(sesion, codigo_normalizado)
    if lista_ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"aviso": "No encontramos esa clase. Revisa el código e inténtalo de nuevo."},
        )

    return plantillas.TemplateResponse(
        request,
        "seleccionar_nino.html",
        {
            "codigo": codigo_normalizado,
            "ninos": lista_ninos,
            "avatares": ninos.AVATARES,
        },
    )


@router.post("/entrar/{codigo}")
def procesar_seleccion(
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[
        Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"],
        Form(),
    ],
    request: Request,
    sesion: SesionDep,
) -> RedirectResponse:
    resultado = ninos.ingresar_nino(
        sesion, codigo.strip().upper(), nino_id, avatar
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase o niño no encontrado.",
        )

    request.session["nino_id"] = resultado["id"]
    return RedirectResponse("/juego", status_code=status.HTTP_303_SEE_OTHER)


def _nino_de_la_pagina(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int) or isinstance(nino_id, bool):
        return None

    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
    return nino


@router.get("/juego", response_class=HTMLResponse, response_model=None)
def pagina_juego(request: Request, sesion: SesionDep) -> HTMLResponse | RedirectResponse:
    nino = _nino_de_la_pagina(request, sesion)
    if nino is None:
        return RedirectResponse("/entrar", status_code=status.HTTP_303_SEE_OTHER)

    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {"nino": nino, "actividades": actividades},
    )


@router.get(
    "/juego/{actividad_id}", response_class=HTMLResponse, response_model=None
)
def pagina_jugar(
    request: Request, actividad_id: int, sesion: SesionDep
) -> HTMLResponse | RedirectResponse:
    nino = _nino_de_la_pagina(request, sesion)
    if nino is None:
        return RedirectResponse("/entrar", status_code=status.HTTP_303_SEE_OTHER)

    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )

    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
