# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Actividades 1 a 5 del Taller 8 están completadas: especificación del MVP, modelos y conexión DB, pruebas de aceptación, API de actividades y carga de contenido inicial. La carga inicial de Geografía de Colombia y Memoria de parejas está verificada y no duplica datos al ejecutarse más de una vez. `python -m pytest -v` pasa todas las pruebas y `ruff check .` termina con `All checks passed!`. La página de inicio, `/salud`, `/docs` y `/api/version` funcionan en https://plataforma-ludica-r0im.onrender.com.

## Decisiones

| Fecha      | Decisión                                            | Motivo                                                                |
| ---------- | --------------------------------------------------- | --------------------------------------------------------------------- |
| 2026-11-13 | Usar la plantilla del curso con FastAPI y SQLModel  | Es el stack definido para la plataforma lúdica de cursos para niños   |
| 2026-11-13 | Implementar endpoint `/api/version` con `VERSION`   | Consultar la versión centralizada del proyecto de forma automatizada  |

## Siguiente paso

Taller 9: implementar el tablero de 6 parejas (12 cartas) y el contador de fallos por niño para la mecánica Memoria de parejas.
