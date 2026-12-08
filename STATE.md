# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Actividades 1 a 5 del Taller 8 están completadas: especificación del MVP, modelos y conexión DB, pruebas de aceptación, API de actividades y carga de contenido inicial. La carga inicial de Geografía de Colombia y Memoria de parejas está verificada y no duplica datos al ejecutarse más de una vez. La pantalla de trivia, la consulta segura de preguntas, la retroalimentación inmediata y el registro de intentos en hora de Colombia están implementados. La mecánica Memoria de parejas incluye el contador por niño, los endpoints de tablero y progreso, y la pantalla de cartas boca abajo. `python -m pytest -v` pasa todas las pruebas y `ruff check .` termina con `All checks passed!`. La página de inicio, `/salud`, `/docs` y `/api/version` funcionan en https://plataforma-ludica-r0im.onrender.com.

Se implementó el acceso del docente con hash PBKDF2-HMAC-SHA256, 600 000 iteraciones y sal aleatoria de 16 bytes. Las rutas de escritura de actividades quedan protegidas por sesión y las consultas públicas siguen disponibles. La carga inicial crea el docente una sola vez cuando DOCENTE_CONTRASENA tiene valor.

## Decisiones

| Fecha      | Decisión                                            | Motivo                                                                |
| ---------- | --------------------------------------------------- | --------------------------------------------------------------------- |
| 2026-11-13 | Usar la plantilla del curso con FastAPI y SQLModel  | Es el stack definido para la plataforma lúdica de cursos para niños   |
| 2026-11-13 | Implementar endpoint `/api/version` con `VERSION`   | Consultar la versión centralizada del proyecto de forma automatizada  |

## Siguiente paso

Resolver la discrepancia entre el criterio H5 (seis parejas fijas) y el contrato/pruebas actuales (todas las preguntas de la actividad y hasta tres repeticiones); el código sigue el contrato comprobado. Después, validar visualmente el tablero de Memoria de parejas.
