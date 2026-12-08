# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Actividades 1 a 5 del Taller 8 están completadas: especificación del MVP, modelos y conexión DB, pruebas de aceptación, API de actividades y carga de contenido inicial. La carga inicial de Geografía de Colombia y Memoria de parejas está verificada y no duplica datos al ejecutarse más de una vez. La pantalla de trivia, la consulta segura de preguntas, la retroalimentación inmediata y el registro de intentos en hora de Colombia están implementados. La mecánica Memoria de parejas incluye el contador por niño, los endpoints de tablero y progreso, y la pantalla de cartas boca abajo.

Se implementó el acceso del docente con hash PBKDF2-HMAC-SHA256, 600 000 iteraciones y sal aleatoria de 16 bytes. Las rutas de escritura de actividades quedan protegidas por sesión y las consultas públicas siguen disponibles. La carga inicial crea el docente una sola vez cuando DOCENTE_CONTRASENA tiene valor.

El docente puede consultar el progreso agregado por niño en `/api/reporte` y en `/docente/reporte`, con filtro de alias, conteo de actividades distintas, intentos y tiempo acumulado. El reporte HTML convierte el tiempo a minutos con un decimal y permite cerrar la sesión.

Las seis actividades del Taller 9 están implementadas. La verificación actual con `python -m pytest -v` y `ruff check .` está en verde. El proyecto queda listo para la versión `1.0.0` y la etiqueta `v1.0`.

## Decisiones

| Fecha      | Decisión                                            | Motivo                                                                |
| ---------- | --------------------------------------------------- | --------------------------------------------------------------------- |
| 2026-11-13 | Usar la plantilla del curso con FastAPI y SQLModel  | Es el stack definido para la plataforma lúdica de cursos para niños   |
| 2026-11-13 | Implementar endpoint `/api/version` con `VERSION`   | Consultar la versión centralizada del proyecto de forma automatizada  |

## Siguiente paso

El proyecto está preparado para que el desarrollador revise y cree la etiqueta `v1.0`; no se ha creado ningún commit ni etiqueta.
