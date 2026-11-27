// Panel de radicación. Propiedad del Frente D.

export function renderRadicacion(contenedor, radicaciones = []) {
  if (!contenedor) return;
  if (!radicaciones.length) {
    contenedor.innerHTML = '<p class="banner">El caso aún no se ha radicado.</p>';
    return;
  }
  contenedor.innerHTML = `
    <h2>Radicación</h2>
    <table>
      <thead><tr><th>Fecha</th><th>Radicado</th><th>Por correo</th><th>Respuesta</th></tr></thead>
      <tbody>
        ${radicaciones
          .map(
            (r) =>
              `<tr><td>${r.fecha_radicacion}</td><td>${r.numero_radicado || "—"}</td><td>${r.por_correo ? "Sí" : "No"}</td><td>${r.respuesta_entidad || "Pendiente"}</td></tr>`,
          )
          .join("")}
      </tbody>
    </table>`;
}
