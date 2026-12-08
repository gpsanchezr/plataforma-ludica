"""Reglas de negocio para la autenticación del docente."""

from sqlmodel import Session, select

from app.modelos import Docente
from app.servicios.seguridad import generar_hash, verificar_contrasena


def crear_docente(sesion: Session, usuario: str, contrasena: str) -> Docente:
    """Crea el docente una sola vez y nunca guarda la contraseña en texto plano."""
    existente = sesion.exec(
        select(Docente).where(Docente.usuario == usuario)
    ).first()
    if existente is not None:
        return existente

    docente = Docente(
        usuario=usuario,
        hash_contrasena=generar_hash(contrasena),
    )
    sesion.add(docente)
    sesion.commit()
    sesion.refresh(docente)
    return docente


def autenticar(
    sesion: Session,
    usuario: str,
    contrasena: str,
) -> Docente | None:
    """Devuelve el docente si sus credenciales son válidas."""
    docente = sesion.exec(
        select(Docente).where(Docente.usuario == usuario)
    ).first()
    if docente is None:
        return None
    if not verificar_contrasena(contrasena, docente.hash_contrasena):
        return None
    return docente
