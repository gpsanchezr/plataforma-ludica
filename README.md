# Plataforma lúdica de cursos para niños

Prototipo de una plataforma web lúdica de cursos para niños, desarrollado con FastAPI.

- **Aprendiz:** Giseella Patricia Sanchez Rico
- **Curso y mecánica:** Geografía de Colombia / Memoria de parejas
- **Versión:** 1.0.0
- **Aplicación publicada:** [https://plataforma-ludica-r0im.onrender.com](https://plataforma-ludica-r0im.onrender.com)
- **Repositorio:** [https://github.com/gpsanchezr/plataforma-ludica](https://github.com/gpsanchezr/plataforma-ludica)

## Descripción

Aplicación web educativa con FastAPI para el curso **Geografía de Colombia** y la mecánica **Memoria de parejas**, con acceso del niño mediante código de clase, alias y avatar, registro de intentos con hora de Colombia (`America/Bogota`) y consulta de progreso para el docente.

## Funcionalidades

- Entrada del niño por código de clase (`GEOF26`), alias y seis avatares SVG con sesión firmada (`SessionMiddleware`).
- Juego en `/juego` y `/juego/{actividad_id}` con retroalimentación inmediata, registro de intentos sin exponer `respuesta_correcta` en `/api/actividades/{id}/jugar` y tablero de Memoria de parejas con repetición de hasta 3 parejas con `fallos > 0`.
- Autenticación del docente con PBKDF2-HMAC-SHA256 (600.000 iteraciones y sal de 16 bytes) desde `DOCENTE_CONTRASENA`, protección de escritura en `/api/actividades` y reporte en `/docente/reporte` y `/api/reporte`.

## Requisitos

- Python 3.11 o superior y entorno virtual `.venv`.
- Dependencias en `requirements.txt` y `requirements-dev.txt`.
- Variables de entorno `SECRET_KEY` y `DOCENTE_CONTRASENA`; consulte `.env.example` como plantilla, sin valores fijos en el código.

## Ejecución local

En Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
$env:DOCENTE_CONTRASENA = "tu-contraseña"
uvicorn app.main:app --reload
```

En Linux o macOS, cree el entorno con `python3 -m venv .venv` y actívelo con `source .venv/bin/activate`. Antes de iniciar la aplicación, configure la contraseña inicial del docente:

```bash
export DOCENTE_CONTRASENA="tu-contraseña"
uvicorn app.main:app --reload
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000) en el navegador. La documentación de la API está en [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Pruebas

```bash
pytest -v
ruff check .
```

## Despliegue

Despliegue configurado en `render.yaml` para Render. Configure `SECRET_KEY` y `DOCENTE_CONTRASENA` en el entorno del servicio, sin incluir contraseñas ni secretos en el repositorio o capturas.

## Dirección pública

- **Aplicación publicada:** [https://plataforma-ludica-r0im.onrender.com](https://plataforma-ludica-r0im.onrender.com)
- **Repositorio:** [https://github.com/gpsanchezr/plataforma-ludica](https://github.com/gpsanchezr/plataforma-ludica)

## Limitaciones conocidas

- En el plan gratuito de Render, SQLite puede reiniciarse ante nuevos despliegues o suspensiones por inactividad del servicio.
- Si `SECRET_KEY` no está configurada, se genera una clave temporal en memoria que invalida las sesiones al reiniciar.

## Estructura

| Carpeta o archivo | Contenido |
| --- | --- |
| `app/` | Aplicación FastAPI: rutas, servicios, modelos, plantillas y archivos estáticos |
| `app/proyecto.py` | Datos de identificación del proyecto |
| `tests/` | Pruebas automatizadas |
| `specs/` | Especificación, flujo de usuario, plan técnico, tareas y decisiones |
| `prompts/` | Prompts versionados |
| `entregas/` | Respuestas semanales; `entregar.py` genera el PDF |
| `AGENTS.md` | Contexto del proyecto para los agentes de IA |
| `STATE.md` | Estado, decisiones y siguiente paso |
| `render.yaml` | Configuración del despliegue en Render |

## Licencia

MIT. Consulte el archivo LICENSE.
