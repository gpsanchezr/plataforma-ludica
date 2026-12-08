"""Contenido inicial del curso de Geografía de Colombia."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Nino, Pregunta
from app.servicios.docentes import crear_docente


def cargar_datos_iniciales(sesion: Session) -> None:
    """Carga la clase de ejemplo y sus actividades solo si aún no hay clases."""
    contrasena_docente = os.getenv("DOCENTE_CONTRASENA")
    if contrasena_docente:
        crear_docente(sesion, "docente", contrasena_docente)

    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Geografía de Colombia", codigo="GEOF26")
    sesion.add(clase)
    sesion.flush()

    sesion.add_all(
        [
            Nino(alias="Zorrito", avatar="jaguar", clase_id=clase.id),
            Nino(alias="Tortuguita", avatar="tortuga", clase_id=clase.id),
            Nino(alias="Colibrí Veloz", avatar="colibri", clase_id=clase.id),
        ]
    )

    actividades = [
        {
            "titulo": "Regiones naturales de Colombia",
            "descripcion": (
                "Reconoce las regiones naturales del país y algunas de sus "
                "características."
            ),
            "orden": 1,
            "preguntas": [
                {
                    "enunciado": "¿Qué región natural tiene costas sobre el mar Caribe?",
                    "opciones": [
                        "Región Caribe",
                        "Región Andina",
                        "Región Amazónica",
                    ],
                    "respuesta_correcta": "Región Caribe",
                },
                {
                    "enunciado": "¿En qué región natural está Bogotá?",
                    "opciones": [
                        "Región Andina",
                        "Región Caribe",
                        "Región de la Orinoquía",
                    ],
                    "respuesta_correcta": "Región Andina",
                },
                {
                    "enunciado": (
                        "¿En qué región se encuentra gran parte de la selva "
                        "del Amazonas colombiano?"
                    ),
                    "opciones": [
                        "Región Amazónica",
                        "Región Insular",
                        "Región Pacífica",
                    ],
                    "respuesta_correcta": "Región Amazónica",
                },
                {
                    "enunciado": (
                        "¿Qué región se reconoce por sus extensas llanuras "
                        "al este del país?"
                    ),
                    "opciones": [
                        "Región de la Orinoquía",
                        "Región Andina",
                        "Región Insular",
                    ],
                    "respuesta_correcta": "Región de la Orinoquía",
                },
                {
                    "enunciado": (
                        "¿Qué región reúne islas colombianas como "
                        "San Andrés y Providencia?"
                    ),
                    "opciones": [
                        "Región Insular",
                        "Región Caribe",
                        "Región Pacífica",
                    ],
                    "respuesta_correcta": "Región Insular",
                },
            ],
        },
        {
            "titulo": "Montañas, ríos y costas",
            "descripcion": (
                "Explora elementos del relieve y las aguas de Colombia."
            ),
            "orden": 2,
            "preguntas": [
                {
                    "enunciado": (
                        "¿Qué sistema montañoso atraviesa Colombia y se divide "
                        "en tres cordilleras?"
                    ),
                    "opciones": [
                        "Cordillera de los Andes",
                        "Sierra Nevada del Cocuy",
                        "Serranía de la Macarena",
                    ],
                    "respuesta_correcta": "Cordillera de los Andes",
                },
                {
                    "enunciado": "¿Qué océano baña la costa occidental de Colombia?",
                    "opciones": [
                        "Océano Pacífico",
                        "Océano Atlántico",
                        "Océano Índico",
                    ],
                    "respuesta_correcta": "Océano Pacífico",
                },
                {
                    "enunciado": (
                        "¿Qué río recorre Colombia de sur a norte y desemboca "
                        "en el mar Caribe?"
                    ),
                    "opciones": ["Río Magdalena", "Río Amazonas", "Río Orinoco"],
                    "respuesta_correcta": "Río Magdalena",
                },
                {
                    "enunciado": (
                        "¿En qué cordillera se encuentra el volcán Nevado del Ruiz?"
                    ),
                    "opciones": [
                        "Cordillera Central",
                        "Cordillera Occidental",
                        "Cordillera Oriental",
                    ],
                    "respuesta_correcta": "Cordillera Central",
                },
                {
                    "enunciado": (
                        "¿Qué gran río recorre parte de los Llanos Orientales "
                        "y continúa hacia Venezuela?"
                    ),
                    "opciones": ["Río Orinoco", "Río Cauca", "Río Atrato"],
                    "respuesta_correcta": "Río Orinoco",
                },
            ],
        },
        {
            "titulo": "Departamentos y capitales",
            "descripcion": (
                "Relaciona algunos departamentos colombianos con sus capitales."
            ),
            "orden": 3,
            "preguntas": [
                {
                    "enunciado": "¿Cuál es la capital de Colombia?",
                    "opciones": ["Bogotá", "Medellín", "Cali"],
                    "respuesta_correcta": "Bogotá",
                },
                {
                    "enunciado": (
                        "¿Cuál es la capital del departamento de Antioquia?"
                    ),
                    "opciones": ["Medellín", "Manizales", "Bucaramanga"],
                    "respuesta_correcta": "Medellín",
                },
                {
                    "enunciado": (
                        "¿Cuál es la capital del departamento del Valle del Cauca?"
                    ),
                    "opciones": ["Cali", "Popayán", "Pasto"],
                    "respuesta_correcta": "Cali",
                },
                {
                    "enunciado": (
                        "¿Cuál es la capital del departamento del Atlántico?"
                    ),
                    "opciones": ["Barranquilla", "Cartagena", "Santa Marta"],
                    "respuesta_correcta": "Barranquilla",
                },
                {
                    "enunciado": (
                        "¿Cuál es la capital del departamento de Nariño?"
                    ),
                    "opciones": ["Pasto", "Armenia", "Sincelejo"],
                    "respuesta_correcta": "Pasto",
                },
            ],
        },
    ]

    for datos_actividad in actividades:
        preguntas = datos_actividad.pop("preguntas")
        actividad = Actividad(**datos_actividad)
        sesion.add(actividad)
        sesion.flush()

        for datos_pregunta in preguntas:
            sesion.add(Pregunta(**datos_pregunta, actividad_id=actividad.id))

    sesion.commit()
