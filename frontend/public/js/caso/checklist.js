// Panel de checklist documental del caso. Propiedad del Frente A.
// La orquestación de la pantalla vive en ./index.js (Fase 2).

export function renderChecklist(contenedor, incapacidad) {
  if (!contenedor) return;
  const items = incapacidad?.checklist?.items ?? [];
  if (!items.length) {
    contenedor.innerHTML = '<p class="banner">El caso no tiene checklist generado.</p>';
    return;
  }
  contenedor.innerHTML = `
    <h2>Checklist documental</h2>
    <table>
      <thead><tr><th>Documento requerido</th><th>Estado</th></tr></thead>
      <tbody>
        ${items
          .map(
            (item) =>
              `<tr><td>${item.tipo_requerido}</td><td><span class="etiqueta">${item.estado}</span></td></tr>`,
          )
          .join("")}
      </tbody>
    </table>`;
}
