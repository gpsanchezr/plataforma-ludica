# Taller 8: Actividades

Curso: Geografía de Colombia. Mecánica: Memoria de parejas.

## Actividad 1: Especificación del MVP

### Objetivo
Definir el MVP para el curso y la mecánica seleccionados, incluyendo historias de usuario, requisitos funcionales y criterios verificables.

### Referencias
Se consultaron `AGENTS.md`, `specs/spec.md` y `specs/respuestas-cliente.md`. Las respuestas del cliente establecen los avatares permitidos y las reglas de Memoria de parejas.

### Resultado
`specs/spec.md` documenta las historias H1–H6, actividades, contenido inicial, intentos y métricas. `specs/respuestas-cliente.md` documenta las reglas específicas de la mecánica: cada pareja se forma con el enunciado y su respuesta, y el tablero usa seis parejas (12 cartas).

## Actividad 2: Modelo de datos y conexión DB

### Objetivo
Crear el modelo de datos del MVP y la conexión con la base de datos.

### Herramienta y modelo
Copilot, modelo Auto.

### Prompt
## Rol
Actúa como desarrollador backend con experiencia en FastAPI y SQLModel.

## Objetivo
Crear el modelo de datos del MVP y la conexión con la base de datos:
1. En app/modelos/__init__.py, los modelos de tabla Clase, Nino, Actividad, Pregunta e Intento, con los campos del contrato.
2. En app/db.py, la variable motor, la función crear_tablas() y la dependencia obtener_sesion(), que entrega una sesión por petición.
3. En app/main.py, un ciclo de vida (lifespan) que llame a crear_tablas() al iniciar la aplicación.
4. En specs/plan.md, el diagrama entidad-relación en Mermaid, dentro de la sección Modelo de datos.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/plan.md y app/main.py.
Contrato de datos:
- Clase: id, nombre, codigo (texto de 6 caracteres, único).
- Nino: id, alias, avatar, clase_id (clave foránea a Clase).
- Actividad: id, titulo, descripcion (texto opcional, vacío por defecto), orden (entero).
- Pregunta: id, enunciado, opciones (lista de textos), respuesta_correcta, actividad_id (clave foránea a Actividad).
- Intento: id, nino_id, actividad_id, aciertos, total, duracion_segundos, fecha (fecha y hora).

## Restricciones
- Usa exactamente los nombres de clases y campos del contrato.
- Guarda opciones en una columna JSON.
- La URL de la base de datos se lee de la variable de entorno DATABASE_URL, con el valor por defecto sqlite:///./plataforma.db.
- No agregues dependencias: sqlmodel ya está en requirements.txt.
- No crees endpoints ni modifiques las pruebas.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Pregunta(enunciado="¿Cuál es la capital del departamento del Atlántico?", opciones=["Barranquilla", "Cartagena", "Santa Marta"], respuesta_correcta="Barranquilla", actividad_id=1)

## Criterio de éxito
python -m pytest -v pasa todas las pruebas existentes, ruff check . no reporta errores y el comando python -c "import app.main" termina sin errores. No dejes ningún servidor en ejecución. Si después de 3 intentos no se cumple, detente y explica el problema.

### Resultado
Se definieron los cinco modelos, la conexión configurable con DATABASE_URL, la creación de tablas al iniciar la aplicación y el diagrama ER en Mermaid. Las pruebas existentes, Ruff y la importación de app.main pasaron. No se modificaron pruebas ni requirements.txt.

## Actividad 3: Pruebas de aceptación de actividades

### Objetivo
Incorporar el contrato de aceptación para la API de actividades antes de implementar la funcionalidad.

### Archivos de referencia
Se copiaron del paquete del taller `tests/aceptacion/conftest.py` y `tests/aceptacion/test_actividades.py`. Las pruebas usan una base de datos SQLite en memoria.

### Resultado
El contrato cubre listar, crear, consultar, actualizar y eliminar actividades, además de las validaciones para títulos, preguntas, opciones y respuesta correcta. Las pruebas de aceptación se conservan sin modificaciones.

## Actividad 4: API de actividades

### Objetivo
Implementar los endpoints para crear, listar, consultar, actualizar y eliminar actividades con sus preguntas.

### Contrato
- `GET /api/actividades`: lista actividades por orden e incluye preguntas.
- `POST /api/actividades`: crea una actividad y sus preguntas.
- `GET /api/actividades/{id}`: consulta una actividad o responde 404.
- `PUT /api/actividades/{id}`: reemplaza sus datos y preguntas o responde 404.
- `DELETE /api/actividades/{id}`: elimina la actividad y sus preguntas o responde 404.
- Las entradas inválidas responden 422: título vacío, menos de cinco preguntas, menos de tres o más de cuatro opciones, o respuesta correcta fuera de las opciones.

### Restricciones de implementación
La lógica de persistencia vive en `app/servicios/actividades.py`; las rutas y validaciones HTTP viven en `app/rutas/actividades.py`. El router se registra en `app/main.py`. Las sesiones se inyectan con `Annotated[Session, Depends(obtener_sesion)]` para cumplir Ruff B008. No se modifican pruebas ni se agregan dependencias.

### Resultado
Se implementó la API y sus validaciones; las pruebas de aceptación de actividades y Ruff pasan.

## Actividad 5: Contenido inicial del curso

### Objetivo
Cargar al iniciar el curso Geografía de Colombia y sus datos ficticios de ejemplo, después de crear las tablas.

### Contrato de carga
- Una clase descriptiva con código de seis caracteres y tres niños ficticios, con alias de animales y avatares oficiales.
- Tres actividades, cada una con cinco preguntas/parejas, descripción, opciones de 3 a 4 valores y una respuesta correcta incluida.
- Para Memoria de parejas, el enunciado y la respuesta correcta son las dos cartas de una pareja; las opciones incluyen la respuesta y dos distractores.
- No cargar datos si ya existe alguna clase; confirmar la transacción con la sesión recibida.
- Invocar `cargar_datos_iniciales(sesion)` desde el `lifespan` después de `crear_tablas()`.

### Resultado
`app/datos_iniciales.py` carga la clase `GEOF26`, tres niños con avatares válidos y las actividades «Regiones naturales de Colombia», «Montañas, ríos y costas» y «Departamentos y capitales», con cinco preguntas cada una. La carga es idempotente. El arranque de `app/main.py` la invoca después de crear las tablas. `tests/aceptacion/test_datos_iniciales.py` verifica cantidades, opciones, respuesta correcta y ausencia de duplicados.

## Actividad 6: Cierre del Taller 8

### Comprobación de cierre
- Actividades 1 a 5 completadas: especificación, modelos y conexión, pruebas de aceptación, API y contenido inicial.
- `python -m pytest -v` pasa todas las pruebas, incluidas las de actividades y carga inicial.
- `ruff check .` termina con `All checks passed!`.
- No se modifican pruebas, no se agregan dependencias y no se deja ningún servidor en ejecución.

### Siguiente paso
Taller 9: implementar el tablero de seis parejas (12 cartas) y el contador de fallos por niño, según las reglas de Memoria de parejas.
