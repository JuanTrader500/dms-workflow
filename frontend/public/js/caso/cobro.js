// Panel de reconocimiento económico. Propiedad del Frente E.

export function renderCobro(contenedor, reconocimiento) {
  if (!contenedor) return;
  if (!reconocimiento) {
    contenedor.innerHTML = '<p class="banner">Sin reconocimiento económico calculado.</p>';
    return;
  }
  const lineas = reconocimiento.desglose ?? [];
  contenedor.innerHTML = `
    <h2>Reconocimiento económico</h2>
    <table>
      <thead><tr><th>Días</th><th>%</th><th>Responsable</th><th>Valor</th></tr></thead>
      <tbody>
        ${lineas
          .map(
            (l) =>
              `<tr><td>${l.dia_desde}–${l.dia_hasta}</td><td>${l.porcentaje}%</td><td>${l.responsable}</td><td>${l.valor ?? "—"}</td></tr>`,
          )
          .join("")}
      </tbody>
    </table>`;
}
