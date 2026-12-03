// Panel de documentos del caso. Propiedad del Frente B.
import { esc, legible, puedeEscribir } from "./util.js";

const TIPOS = [
  ["CERTIFICADO_INCAPACIDAD", "Certificado de incapacidad"],
  ["EPICRISIS", "Epicrisis (clínico)"],
  ["HISTORIA_CLINICA", "Historia clínica (clínica)"],
  ["FURIPS", "FURIPS"],
  ["REGISTRO_CIVIL", "Registro civil"],
  ["OTRO", "Otro"],
];

export function montarDocumentos(caja, ctx) {
  if (!caja) return;
  const escribible = puedeEscribir(ctx.usuario);
  const documentos = ctx.documentos ?? [];

  const opciones = TIPOS.map(
    ([valor, texto]) => `<option value="${valor}">${texto}</option>`,
  ).join("");

  caja.innerHTML = `
    <h2>Documentos</h2>
    <p class="pista">Solo se aceptan PDF, JPG o PNG. Epicrisis e historia clínica se almacenan, pero nunca se envían a la IA.</p>
    ${
      escribible
        ? `<div class="filtros">
             <label>Tipo<select id="tipo-documento">${opciones}</select></label>
             <label>Archivo<input id="archivo-documento" type="file" accept="application/pdf,image/jpeg,image/png"></label>
             <button type="button" id="subir-documento">Cargar documento</button>
           </div>`
        : ""
    }
    ${
      documentos.length
        ? `<table class="tabla-documentos">
            <thead><tr><th>Archivo</th><th>Formato</th><th>Tipo</th><th>Clínico</th><th>Acciones</th></tr></thead>
            <tbody>
              ${documentos
                .map(
                  (doc) => `
                <tr>
                  <td>${esc(doc.nombre_archivo)}</td>
                  <td>${esc(doc.formato)}</td>
                  <td>${
                    doc.es_clinico || !escribible
                      ? esc(legible(doc.tipo_documento))
                      : `<select data-etiquetar="${doc.id}">${TIPOS.map(
                          ([valor, texto]) =>
                            `<option value="${valor}"${valor === doc.tipo_documento ? " selected" : ""}>${texto}</option>`,
                        ).join("")}</select>`
                  }</td>
                  <td>${doc.es_clinico ? "Sí" : "No"}</td>
                  <td>${
                    doc.es_clinico || !escribible
                      ? "—"
                      : `<button type="button" class="secundario" data-extraer="${doc.id}">Extraer con IA</button>`
                  }</td>
                </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">Sin documentos cargados.</p>'
    }
    <p id="msg-documentos" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-documentos");

  caja.querySelector("#subir-documento")?.addEventListener("click", async () => {
    const archivo = caja.querySelector("#archivo-documento")?.files?.[0];
    if (!archivo) {
      mensaje.className = "error";
      mensaje.textContent = "Seleccione un archivo.";
      return;
    }
    const formulario = new FormData();
    formulario.append("incapacidad", ctx.id);
    formulario.append("tipo_documento", caja.querySelector("#tipo-documento").value);
    formulario.append("archivo", archivo);
    try {
      await ctx.api("/documentos/", { method: "POST", form: formulario });
      ctx.avisar("Documento cargado. Ejecute la extracción de IA cuando corresponda.");
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.message;
    }
  });

  for (const select of caja.querySelectorAll("[data-etiquetar]")) {
    select.addEventListener("change", async () => {
      try {
        await ctx.api(`/documentos/${select.dataset.etiquetar}/`, {
          method: "PATCH",
          body: { tipo_documento: select.value },
        });
        ctx.avisar("Tipo de documento actualizado.");
        await ctx.recargar();
      } catch (err) {
        mensaje.className = "error";
        mensaje.textContent = err.message;
      }
    });
  }

  for (const boton of caja.querySelectorAll("[data-extraer]")) {
    boton.addEventListener("click", async () => {
      boton.disabled = true;
      mensaje.className = "pista";
      mensaje.textContent = "Extrayendo datos con IA…";
      try {
        const datos = await ctx.api(`/documentos/${boton.dataset.extraer}/extraer/`, {
          method: "POST",
          body: {},
        });
        if (datos.estado === "VERIFICACION_MANUAL") {
          ctx.avisar(
            "La IA no está disponible o el cupo se agotó: continúe en verificación manual.",
            "error",
          );
        } else {
          ctx.avisar(`Extracción completada: ${datos.estado}.`);
        }
        await ctx.recargar();
      } catch (err) {
        boton.disabled = false;
        mensaje.className = "error";
        mensaje.textContent = err.datos?.detalle || err.message;
      }
    });
  }
}
