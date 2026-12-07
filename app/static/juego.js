const contenedorJuego = document.getElementById("juego");

if (contenedorJuego) {
  const actividadId = Number(contenedorJuego.dataset.actividadId);
  const progreso = document.getElementById("progreso");
  const tablero = document.getElementById("tablero");
  const retroalimentacion = document.getElementById("retroalimentacion");
  const botonSiguiente = document.getElementById("siguiente");
  const inicio = Date.now();

  let cartas = [];
  let seleccionadas = [];
  let preguntasFallidas = new Set();
  let parejasDescubiertas = 0;
  let aciertosPrimerIntento = 0;
  let bloqueado = false;
  let partidaCompleta = false;
  let registrandoIntento = false;

  function mostrarError(mensaje, error) {
    console.error(mensaje, error);
    retroalimentacion.textContent = mensaje;
    retroalimentacion.classList.add("error");
  }

  function actualizarProgreso() {
    progreso.textContent =
      `Parejas descubiertas: ${parejasDescubiertas} de ${cartas.length / 2}`;
  }

  function mezclar(elementos) {
    for (let indice = elementos.length - 1; indice > 0; indice -= 1) {
      const otroIndice = Math.floor(Math.random() * (indice + 1));
      [elementos[indice], elementos[otroIndice]] = [
        elementos[otroIndice],
        elementos[indice],
      ];
    }
    return elementos;
  }

  async function enviarResultado(preguntaId, primerIntento) {
    const respuesta = await fetch("/api/memoria/resultado", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pregunta_id: preguntaId,
        primer_intento: primerIntento,
      }),
    });
    if (!respuesta.ok) {
      throw new Error(`El servidor respondió ${respuesta.status}.`);
    }
    return respuesta.json();
  }

  function ocultarCartas(seleccion) {
    seleccion.forEach((carta) => {
      carta.revelada = false;
      carta.boton.textContent = "?";
      carta.boton.setAttribute("aria-pressed", "false");
      carta.boton.classList.remove("revelada");
    });
  }

  async function registrarIntento() {
    if (registrandoIntento || !partidaCompleta) return;
    registrandoIntento = true;
    botonSiguiente.disabled = true;

    try {
      const respuesta = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: actividadId,
          aciertos: aciertosPrimerIntento,
          total: cartas.length / 2,
          duracion_segundos: Math.floor((Date.now() - inicio) / 1000),
        }),
      });
      if (!respuesta.ok) {
        throw new Error(`El servidor respondió ${respuesta.status}.`);
      }

      progreso.textContent = "Actividad completada";
      retroalimentacion.textContent =
        `Registraste ${aciertosPrimerIntento} de ${cartas.length / 2} parejas al primer intento. ¡Buen trabajo!`;
      retroalimentacion.classList.remove("error");
      botonSiguiente.hidden = true;
    } catch (error) {
      botonSiguiente.disabled = false;
      botonSiguiente.hidden = false;
      mostrarError(
        "No pudimos guardar tu intento. Usa el botón para reintentarlo.",
        error,
      );
    } finally {
      registrandoIntento = false;
    }
  }

  async function resolverSeleccion() {
    const [primera, segunda] = seleccionadas;
    const esPareja =
      primera.preguntaId === segunda.preguntaId &&
      primera.tipo !== segunda.tipo;

    bloqueado = true;
    if (esPareja) {
      const primerIntento = !preguntasFallidas.has(primera.preguntaId);
      try {
        if (primerIntento) {
          await enviarResultado(primera.preguntaId, true);
          aciertosPrimerIntento += 1;
        }

        primera.resuelta = true;
        segunda.resuelta = true;
        primera.boton.classList.add("resuelta");
        segunda.boton.classList.add("resuelta");
        primera.boton.disabled = true;
        segunda.boton.disabled = true;
        parejasDescubiertas += 1;
        seleccionadas = [];
        actualizarProgreso();
        retroalimentacion.textContent = primerIntento
          ? "¡Encontraste la pareja al primer intento!"
          : "¡Encontraste la pareja!";
        retroalimentacion.classList.remove("error");

        if (parejasDescubiertas === cartas.length / 2) {
          partidaCompleta = true;
          await registrarIntento();
        } else {
          bloqueado = false;
        }
      } catch (error) {
        ocultarCartas([primera, segunda]);
        seleccionadas = [];
        bloqueado = false;
        mostrarError(
          "No pudimos registrar el resultado de la pareja. Inténtalo otra vez.",
          error,
        );
      }
      return;
    }

    preguntasFallidas.add(primera.preguntaId);
    preguntasFallidas.add(segunda.preguntaId);
    try {
      await enviarResultado(primera.preguntaId, false);
      await enviarResultado(segunda.preguntaId, false);
    } catch (error) {
      mostrarError(
        "No pudimos registrar los fallos. Recarga la página para volver a jugar.",
        error,
      );
      return;
    }

    retroalimentacion.textContent = "No forman una pareja. ¡Sigue intentando!";
    retroalimentacion.classList.remove("error");
    window.setTimeout(() => {
      ocultarCartas([primera, segunda]);
      seleccionadas = [];
      bloqueado = false;
    }, 900);
  }

  function seleccionarCarta(carta) {
    if (bloqueado || carta.resuelta || carta.revelada) return;

    carta.revelada = true;
    carta.boton.textContent = carta.contenido;
    carta.boton.setAttribute("aria-pressed", "true");
    carta.boton.classList.add("revelada");
    seleccionadas.push(carta);

    if (seleccionadas.length === 2) {
      resolverSeleccion();
    }
  }

  function mostrarTablero(parejas) {
    cartas = mezclar(
      parejas.flatMap((pareja) => [
        {
          preguntaId: pareja.pregunta_id,
          tipo: "enunciado",
          contenido: pareja.enunciado,
          revelada: false,
          resuelta: false,
        },
        {
          preguntaId: pareja.pregunta_id,
          tipo: "respuesta",
          contenido: pareja.respuesta,
          revelada: false,
          resuelta: false,
        },
      ]),
    );

    if (parejas.length === 0) {
      progreso.textContent = "Esta actividad todavía no tiene parejas.";
      return;
    }

    cartas.forEach((carta) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton carta";
      boton.textContent = "?";
      boton.setAttribute("aria-label", "Voltear carta");
      boton.setAttribute("aria-pressed", "false");
      boton.addEventListener("click", () => seleccionarCarta(carta));
      carta.boton = boton;
      tablero.append(boton);
    });
    actualizarProgreso();
  }

  async function cargarTablero() {
    try {
      const respuesta = await fetch(
        `/api/actividades/${actividadId}/tablero`,
      );
      if (!respuesta.ok) {
        throw new Error(`El servidor respondió ${respuesta.status}.`);
      }
      const datos = await respuesta.json();
      mostrarTablero(datos.parejas);
    } catch (error) {
      progreso.textContent = "No pudimos cargar el tablero.";
      mostrarError("Recarga la página para volver a intentarlo.", error);
    }
  }

  botonSiguiente.addEventListener("click", registrarIntento);
  cargarTablero();
}
