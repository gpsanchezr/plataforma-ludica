const contenedorJuego = document.getElementById("juego");

if (contenedorJuego) {
  const actividadId = Number(contenedorJuego.dataset.actividadId);
  const progreso = document.getElementById("progreso");
  const enunciado = document.getElementById("enunciado");
  const opciones = document.getElementById("opciones");
  const retroalimentacion = document.getElementById("retroalimentacion");
  const botonSiguiente = document.getElementById("siguiente");
  const inicio = Date.now();

  let preguntas = [];
  let indicePregunta = 0;
  let aciertos = 0;
  let respuestaEnviada = false;

  function mostrarError(mensaje, error) {
    console.error(mensaje, error);
    retroalimentacion.textContent = mensaje;
    retroalimentacion.classList.add("error");
  }

  function mostrarPregunta() {
    const pregunta = preguntas[indicePregunta];
    progreso.textContent = `Pregunta ${indicePregunta + 1} de ${preguntas.length}`;
    enunciado.textContent = pregunta.enunciado;
    opciones.replaceChildren();
    retroalimentacion.textContent = "";
    retroalimentacion.classList.remove("correcto", "incorrecto", "error");
    botonSiguiente.hidden = true;
    respuestaEnviada = false;

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton opcion";
      boton.textContent = opcion;
      boton.addEventListener("click", () => enviarRespuesta(pregunta, opcion));
      opciones.append(boton);
    });
  }

  async function enviarRespuesta(pregunta, respuesta) {
    if (respuestaEnviada) return;
    respuestaEnviada = true;
    opciones.querySelectorAll("button").forEach((boton) => {
      boton.disabled = true;
    });

    try {
      const respuestaApi = await fetch(
        `/api/actividades/${actividadId}/respuestas`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ pregunta_id: pregunta.id, respuesta }),
        },
      );
      if (!respuestaApi.ok) {
        throw new Error(`El servidor respondió ${respuestaApi.status}.`);
      }

      const resultado = await respuestaApi.json();
      if (resultado.correcta) {
        aciertos += 1;
        retroalimentacion.textContent = "¡Correcto! Muy bien.";
        retroalimentacion.classList.add("correcto");
      } else {
        retroalimentacion.textContent =
          `No es esa. La respuesta correcta es: ${resultado.respuesta_correcta}`;
        retroalimentacion.classList.add("incorrecto");
      }

      botonSiguiente.textContent =
        indicePregunta === preguntas.length - 1
          ? "Terminar actividad"
          : "Siguiente pregunta";
      botonSiguiente.hidden = false;
    } catch (error) {
      respuestaEnviada = false;
      opciones.querySelectorAll("button").forEach((boton) => {
        boton.disabled = false;
      });
      mostrarError("No pudimos registrar tu respuesta. Inténtalo otra vez.", error);
    }
  }

  async function registrarIntento() {
    botonSiguiente.disabled = true;
    try {
      const respuestaApi = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: actividadId,
          aciertos,
          total: preguntas.length,
          duracion_segundos: Math.floor((Date.now() - inicio) / 1000),
        }),
      });
      if (!respuestaApi.ok) {
        throw new Error(`El servidor respondió ${respuestaApi.status}.`);
      }

      progreso.textContent = "Actividad completada";
      enunciado.textContent = `Obtuviste ${aciertos} de ${preguntas.length} aciertos.`;
      opciones.replaceChildren();
      retroalimentacion.textContent = "Tu intento quedó guardado. ¡Buen trabajo!";
      retroalimentacion.classList.remove("error");
      botonSiguiente.hidden = true;
    } catch (error) {
      botonSiguiente.disabled = false;
      mostrarError("No pudimos guardar tu intento. Vuelve a intentarlo.", error);
    }
  }

  botonSiguiente.addEventListener("click", () => {
    if (indicePregunta === preguntas.length - 1) {
      registrarIntento();
      return;
    }
    indicePregunta += 1;
    mostrarPregunta();
  });

  async function cargarPreguntas() {
    try {
      const respuestaApi = await fetch(
        `/api/actividades/${actividadId}/jugar`,
      );
      if (!respuestaApi.ok) {
        throw new Error(`El servidor respondió ${respuestaApi.status}.`);
      }

      const actividad = await respuestaApi.json();
      preguntas = actividad.preguntas;
      if (preguntas.length === 0) {
        progreso.textContent = "Esta actividad todavía no tiene preguntas.";
        enunciado.textContent = "";
        return;
      }
      mostrarPregunta();
    } catch (error) {
      progreso.textContent = "No pudimos cargar la actividad.";
      mostrarError("Recarga la página para volver a intentarlo.", error);
    }
  }

  cargarPreguntas();
}
