// Panel de documentos del caso. Propiedad del Frente B.

export function renderDocumentos(contenedor, documentos = []) {
  if (!contenedor) return;
  if (!documentos.length) {
    contenedor.innerHTML = '<p class="banner">Sin documentos cargados.</p>';
    return;
  }
  contenedor.innerHTML = `
    <h2>Documentos</h2>
    <table>
      <thead><tr><th>Archivo</th><th>Tipo</th><th>Clínico</th></tr></thead>
      <tbody>
        ${documentos
          .map(
            (doc) =>
              `<tr><td>${doc.nombre_archivo}</td><td>${doc.tipo_documento}</td><td>${doc.es_clinico ? "Sí" : "No"}</td></tr>`,
          )
          .join("")}
      </tbody>
    </table>`;
}
