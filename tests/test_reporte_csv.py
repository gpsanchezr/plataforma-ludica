import csv
import io
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import (
    Actividad,
    Clase,
    FalloPareja,
    Intento,
    Nino,
    Pregunta,
)
from app.servicios.docentes import crear_docente

USUARIO = "docente"
CONTRASENA = "ClaveTestDocenteSegura2026"


@pytest.fixture
def cliente_reporte():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)

    with Session(motor) as sesion:
        clase = Clase(nombre="Clase de prueba", codigo="ABC123")
        sesion.add(clase)
        sesion.flush()
        colibri = Nino(alias="Colibri", avatar="colibri", clase_id=clase.id)
        tortuga = Nino(alias="Tortuga", avatar="tortuga", clase_id=clase.id)
        actividad = Actividad(titulo="Actividad de prueba", orden=1)
        sesion.add_all([colibri, tortuga, actividad])
        sesion.flush()
        pregunta_con_fallos = Pregunta(
            enunciado="Pregunta 1",
            opciones=["A", "B"],
            respuesta_correcta="A",
            actividad_id=actividad.id,
        )
        pregunta_sin_fallos = Pregunta(
            enunciado="Pregunta 2",
            opciones=["A", "B"],
            respuesta_correcta="A",
            actividad_id=actividad.id,
        )
        sesion.add_all([pregunta_con_fallos, pregunta_sin_fallos])
        sesion.flush()
        for duracion in (60, 65):
            sesion.add(
                Intento(
                    nino_id=colibri.id,
                    actividad_id=actividad.id,
                    aciertos=1,
                    total=2,
                    duracion_segundos=duracion,
                    fecha=datetime(2026, 12, 1, 10, 0),
                )
            )
        sesion.add_all(
            [
                FalloPareja(
                    nino_id=colibri.id,
                    pregunta_id=pregunta_con_fallos.id,
                    fallos=2,
                ),
                FalloPareja(
                    nino_id=colibri.id,
                    pregunta_id=pregunta_sin_fallos.id,
                    fallos=0,
                ),
            ]
        )
        crear_docente(sesion, USUARIO, CONTRASENA)
        sesion.commit()

        app.dependency_overrides[obtener_sesion] = lambda: sesion
        try:
            yield TestClient(app)
        finally:
            app.dependency_overrides.pop(obtener_sesion, None)

    motor.dispose()


def _ingresar_como_docente(cliente: TestClient) -> None:
    respuesta = cliente.post(
        "/api/docente/ingreso",
        json={"usuario": USUARIO, "contrasena": CONTRASENA},
    )
    assert respuesta.status_code == 200


def test_reporte_csv_requiere_docente(cliente_reporte: TestClient):
    respuesta = cliente_reporte.get("/docente/reporte.csv", follow_redirects=False)
    assert respuesta.status_code == 401


def test_reporte_csv_descarga_csv(cliente_reporte: TestClient):
    _ingresar_como_docente(cliente_reporte)

    respuesta = cliente_reporte.get("/docente/reporte.csv")

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "text/csv; charset=utf-8"
    assert (
        respuesta.headers["content-disposition"]
        == 'attachment; filename="reporte.csv"'
    )
    filas = list(csv.reader(io.StringIO(respuesta.text)))
    assert filas == [
        [
            "alias",
            "intentos",
            "actividades_completadas",
            "tiempo_minutos",
            "parejas_con_fallos",
        ],
        ["Colibri", "2", "1", "2.1", "1"],
        ["Tortuga", "0", "0", "0.0", "0"],
    ]


def test_reporte_csv_filtra_por_alias(cliente_reporte: TestClient):
    _ingresar_como_docente(cliente_reporte)

    respuesta = cliente_reporte.get("/docente/reporte.csv", params={"alias": "tort"})

    filas = list(csv.reader(io.StringIO(respuesta.text)))
    assert respuesta.status_code == 200
    assert filas[1:] == [["Tortuga", "0", "0", "0.0", "0"]]
