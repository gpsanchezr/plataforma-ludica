"""Modelos de datos de la plataforma."""

from datetime import datetime

from sqlalchemy import JSON, CheckConstraint, Column, DateTime, UniqueConstraint
from sqlmodel import Field, SQLModel


class Clase(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(min_length=6, max_length=6, unique=True, index=True)


class Docente(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    usuario: str = Field(unique=True, index=True)
    hash_contrasena: str


class Nino(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")


class Actividad(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = ""
    orden: int


class Pregunta(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    enunciado: str
    opciones: list[str] = Field(sa_column=Column(JSON, nullable=False))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")


class Intento(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(sa_column=Column(DateTime))


class FalloPareja(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("nino_id", "pregunta_id", name="uq_fallo_nino_pregunta"),
        CheckConstraint("fallos >= 0", name="ck_fallo_no_negativo"),
    )

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    pregunta_id: int = Field(foreign_key="pregunta.id")
    fallos: int = Field(default=0)
