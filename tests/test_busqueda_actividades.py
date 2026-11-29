"""Pruebas de búsqueda en el listado de actividades."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Pregunta


@pytest.fixture
def cliente():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)

    with Session(motor) as sesion:
        ejemplos = [
            (
                "Ríos colombianos",
                "Explora las cuencas del país.",
                "¿Qué río desemboca en el mar Caribe?",
            ),
            (
                "Montañas",
                "Conoce las cordilleras.",
                "¿Cuál es la montaña más alta?",
            ),
        ]
        for orden, (titulo, descripcion, enunciado) in enumerate(ejemplos, start=1):
            actividad = Actividad(titulo=titulo, descripcion=descripcion, orden=orden)
            sesion.add(actividad)
            sesion.flush()
            sesion.add(
                Pregunta(
                    enunciado=enunciado,
                    opciones=["A", "B", "C"],
                    respuesta_correcta="A",
                    actividad_id=actividad.id,
                )
            )
        sesion.commit()

        app.dependency_overrides[obtener_sesion] = lambda: sesion
        yield TestClient(app)
        app.dependency_overrides.pop(obtener_sesion, None)

    motor.dispose()


@pytest.mark.parametrize(
    ("buscar", "titulo_esperado"),
    [
        ("  rÍoS  ", "Ríos colombianos"),
        ("  CUENCAS  ", "Ríos colombianos"),
        ("  DESEMBOCA  ", "Ríos colombianos"),
    ],
    ids=["titulo", "descripcion", "enunciado"],
)
def test_buscar_filtra_por_titulo_descripcion_o_enunciado(
    cliente, buscar, titulo_esperado
):
    respuesta = cliente.get("/api/actividades", params={"buscar": buscar})

    assert respuesta.status_code == 200
    assert [actividad["titulo"] for actividad in respuesta.json()] == [titulo_esperado]


@pytest.mark.parametrize("buscar", [None, "   "], ids=["sin_parametro", "solo_espacios"])
def test_buscar_vacio_devuelve_todas_las_actividades(cliente, buscar):
    parametros = {"buscar": buscar} if buscar is not None else None
    respuesta = cliente.get("/api/actividades", params=parametros)

    assert respuesta.status_code == 200
    assert [actividad["titulo"] for actividad in respuesta.json()] == [
        "Ríos colombianos",
        "Montañas",
    ]
