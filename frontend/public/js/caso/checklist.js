// Panel de checklist documental del caso. Propiedad del Frente A.
import { esc, legible, puedeEscribir } from "./util.js";

const CLASE_ESTADO = { CARGADO: " ok", PENDIENTE: " alerta" };

export function montarChecklist(caja, ctx) {
  if (!caja) return;
  const items = ctx.incapacidad?.checklist?.items ?? [];
  const escribible = puedeEscribir(ctx.usuario);

  if (!items.length) {
    caja.innerHTML = `
      <h2>Checklist documental</h2>
      <p class="banner error">El caso no tiene checklist generado.</p>`;
    return;
  }

  caja.innerHTML = `
    <h2>Checklist documental</h2>
    <p class="pista">Documentos exigidos por tipo de caso. Complete cada ítem para poder validar el caso.</p>
    <table>
      <thead><tr><th>Documento requerido</th><th>Estado</th><th>Cargar</th></tr></thead>
      <tbody>
        ${items
          .map(
            (item) => `
          <tr>
            <td>${esc(legible(item.tipo_requerido))}</td>
            <td><span class="etiqueta${CLASE_ESTADO[item.estado] ?? ""}">${esc(legible(item.estado))}</span></td>
            <td>${
              item.estado === "PENDIENTE" && escribible
                ? `<input type="file" accept="application/pdf,image/jpeg,image/png" data-archivo="${item.id}" data-tipo="${esc(item.tipo_requerido)}">
                   <button type="button" class="secundario" data-subir="${item.id}">Subir</button>`
                : item.estado === "CARGADO"
                  ? "Cargado"
                  : "—"
            }</td>
          </tr>`,
          )
          .join("")}
      </tbody>
    </table>
    ${
      (ctx.incapacidad.avisos ?? []).length
        ? `<h3>Avisos de subsanación</h3>
           <ul class="lista-discrepancias">
             ${ctx.incapacidad.avisos
               .map(
                 (a) =>
                   `<li class="discrepancia">Aviso ${a.numero}: límite ${esc(a.fecha_limite)} · ${a.respondido ? "respondido" : "pendiente"}</li>`,
               )
               .join("")}
           </ul>`
        : ""
    }
    ${
      escribible
        ? `<div class="acciones">
             <button type="button" id="validar-checklist">Validar completitud</button>
           </div>`
        : ""
    }
    <p id="msg-checklist" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-checklist");

  for (const boton of caja.querySelectorAll("[data-subir]")) {
    boton.addEventListener("click", async () => {
      const idItem = boton.dataset.subir;
      const input = caja.querySelector(`[data-archivo="${idItem}"]`);
      const archivo = input?.files?.[0];
      if (!archivo) {
        mensaje.className = "error";
        mensaje.textContent = "Seleccione un archivo PDF, JPG o PNG.";
        return;
      }
      boton.disabled = true;
      const formulario = new FormData();
      formulario.append("incapacidad", ctx.id);
      formulario.append("tipo_documento", input.dataset.tipo);
      formulario.append("archivo", archivo);
      try {
        await ctx.api("/documentos/", { method: "POST", form: formulario });
        await ctx.api(`/incapacidades/${ctx.id}/validar-completitud/`, { method: "POST", body: {} });
        ctx.avisar("Documento cargado y checklist recalculado.");
        await ctx.recargar();
      } catch (err) {
        boton.disabled = false;
        mensaje.className = "error";
        mensaje.textContent = err.message;
      }
    });
  }

  caja.querySelector("#validar-checklist")?.addEventListener("click", async () => {
    try {
      const resultado = await ctx.api(`/incapacidades/${ctx.id}/validar-completitud/`, {
        method: "POST",
        body: {},
      });
      if (resultado.completo) {
        ctx.avisar("Checklist completo: el caso queda listo para la validación de IA.");
      } else {
        const faltan = resultado.faltantes.map((f) => legible(f.tipo_requerido)).join(", ");
        mensaje.className = "error";
        mensaje.textContent = `Faltan documentos: ${faltan}.`;
      }
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.message;
    }
  });
}
