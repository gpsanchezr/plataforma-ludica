"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.rutas.dependencias import SesionDep
from app.servicios import ninos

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


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
