import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Clase, FalloPareja, Nino, Pregunta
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
        nino = Nino(alias="Colibri", avatar="colibri", clase_id=clase.id)
        actividad = Actividad(titulo="Actividad de prueba", orden=1)
        sesion.add_all([nino, actividad])
        sesion.flush()
        preguntas = [
            Pregunta(
                enunciado=f"Pregunta {numero}",
                opciones=["A", "B"],
                respuesta_correcta="A",
                actividad_id=actividad.id,
            )
            for numero in range(1, 3)
        ]
        sesion.add_all(preguntas)
        sesion.flush()
        sesion.add_all(
            [
                FalloPareja(
                    nino_id=nino.id,
                    pregunta_id=preguntas[0].id,
                    fallos=2,
                ),
                FalloPareja(
                    nino_id=nino.id,
                    pregunta_id=preguntas[1].id,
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


def test_reporte_mecanica_requiere_docente(cliente_reporte: TestClient):
    respuesta = cliente_reporte.get("/docente/reporte", follow_redirects=False)
    assert respuesta.status_code == 303
    assert respuesta.headers["location"] == "/docente/ingreso"


def test_reporte_mecanica_muestra_conteo_de_parejas_con_fallos(
    cliente_reporte: TestClient,
):
    _ingresar_como_docente(cliente_reporte)

    respuesta = cliente_reporte.get("/docente/reporte")

    assert respuesta.status_code == 200
    assert "<th scope=\"col\">Parejas con fallos</th>" in respuesta.text
    assert "<td>1</td>" in respuesta.text
