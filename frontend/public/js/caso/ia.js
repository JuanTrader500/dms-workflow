// Panel de validación de IA lado a lado (datos extraídos vs. registrados). Frente C.
// La interacción completa se implementa en Fase 2 (F2-02).

export function renderIA(contenedor, datos) {
  if (!contenedor) return;
  if (!datos) {
    contenedor.innerHTML = '<p class="banner">Sin extracción de IA para este caso.</p>';
    return;
  }
  const discrepancias = datos.discrepancias ?? [];
  contenedor.innerHTML = `
    <h2>Validación de IA</h2>
    <p>Confianza: <strong>${Number(datos.confianza ?? 0).toFixed(2)}</strong> · Estado: ${datos.estado}</p>
    ${
      discrepancias.length
        ? `<ul>${discrepancias
            .map(
              (d) =>
                `<li class="discrepancia">${d.campo}: registrado ${d.registrado} / extraído ${d.extraido} (${d.motivo})</li>`,
            )
            .join("")}</ul>`
        : '<p class="banner">Sin discrepancias.</p>'
    }`;
}
