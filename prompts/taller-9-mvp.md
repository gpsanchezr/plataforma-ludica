# Taller 9: MVP versión 1.0.0

## Objetivo

Cerrar las seis actividades del Taller 9, alinear la versión de la aplicación con `1.0.0`, dejar documentadas las lecciones operativas y preparar el proyecto para la etiqueta `v1.0`.

## Herramienta y modelo

Copilot, modelo Auto.

## Prompt

### 1. Rol

Actúa como desarrollador web con experiencia en FastAPI, SQLModel, Jinja2, seguridad de sesiones y documentación de proyectos.

### 2. Objetivo de trabajo

Completa los cambios de cierre del Taller 9 para que la aplicación, la documentación del agente y el estado del proyecto reflejen el MVP versión `1.0.0`.

### 3. Contexto del proyecto

La plataforma es un curso lúdico infantil de Geografía de Colombia con mecánica Memoria de parejas. Los niños ingresan con código de clase, alias y avatar; los docentes gestionan actividades y consultan el reporte de progreso. La autenticación del docente usa una contraseña inicial configurada en `DOCENTE_CONTRASENA`.

### 4. Archivos y cambios

- En `app/proyecto.py`, centraliza la versión como `1.0.0`.
- En `AGENTS.md`, amplía las lecciones aprendidas con las reglas verificadas de pruebas de aceptación, seguridad, sesiones, mecánica, fechas y ejecución segura de pruebas.
- En `STATE.md`, registra las seis actividades del Taller 9, el resultado de pytest y Ruff, y que el proyecto está listo para la versión `1.0.0` y la etiqueta `v1.0`.
- En `prompts/taller-9-mvp.md`, conserva este registro completo y autosuficiente.

### 5. Restricciones

No modificar ni borrar pruebas de `tests/aceptacion/`, no incluir claves ni contraseñas en archivos o salidas, y no crear commits ni etiquetas. Mantén los cambios limitados al cierre del Taller 9.

### 6. Criterio de éxito

`python -m pytest -v` pasa toda la suite, `ruff check .` termina con `All checks passed!`, y las seis secciones describen instrucciones completas y ejecutables.

## Resultado

Se actualizaron la versión central de la aplicación, las lecciones aprendidas y el estado del proyecto. Las seis actividades del Taller 9 quedan registradas como completadas; las pruebas y Ruff se ejecutaron después de los cambios con resultado satisfactorio.
