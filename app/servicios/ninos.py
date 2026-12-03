"""Operaciones de persistencia para los niños y su ingreso."""

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES = ("colibri", "tortuga", "delfin", "jaguar", "buho", "rana")


def _representar_nino(nino: Nino) -> dict[str, int | str]:
    return {"id": nino.id, "alias": nino.alias, "avatar": nino.avatar}


def listar_ninos_de_clase(
    sesion: Session, codigo: str
) -> list[dict[str, int | str]] | None:
    """Devuelve los niños de una clase en orden de ID, o None si no existe."""
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo)).first()
    if clase is None or clase.id is None:
        return None

    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return [_representar_nino(nino) for nino in ninos if nino.id is not None]


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> dict[str, int | str] | None:
    """Guarda el avatar si el niño pertenece a la clase indicada."""
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo)).first()
    if clase is None or clase.id is None:
        return None

    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None

    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return _representar_nino(nino)
