// Panel de radicación y asociación de entidad. Propiedad del Frente D.
import { apiBlob } from "../api.js";
import { esc, hoyISO, legible, puedeEscribir } from "./util.js";

export function montarRadicacion(caja, ctx) {
  if (!caja) return;
  const inc = ctx.incapacidad;
  const radicaciones = ctx.radicaciones ?? [];
  const escribible = puedeEscribir(ctx.usuario);
  const entidad = ctx.entidades.find((e) => e.id === inc.entidad) ?? null;
  const entidadFaltante = !inc.entidad;
  const checklistCompleto = inc.checklist?.completo ?? false;
  const bloqueado = inc.estado === "EN_REVISION_INCONSISTENCIA";
  const puedeRadicar =
    escribible && !entidadFaltante && checklistCompleto && inc.estado === "VALIDADA";
  const pendiente = radicaciones.find((r) => !r.respuesta_entidad);

  caja.innerHTML = `
    <h2>Radicación</h2>
    ${
      entidadFaltante
        ? `<div class="filtros">
             <label>Entidad EPS/ARL<select id="entidad">
               <option value="">Seleccione…</option>
               ${ctx.entidades.map((e) => `<option value="${e.id}">${esc(e.nombre)}</option>`).join("")}
             </select></label>
             ${escribible ? '<button type="button" id="asociar-entidad">Asociar entidad y calcular plazo</button>' : ""}
           </div>`
        : `<p><strong>Entidad:</strong> ${esc(entidad?.nombre ?? `#${inc.entidad}`)} ·
             <strong>Canal:</strong> ${entidad?.transcripcion_por_correo ? "Correo" : "Portal"} ·
             <strong>Límite de transcripción:</strong> ${esc(inc.fecha_limite_transcripcion ?? "sin calcular")}</p>`
    }
    ${bloqueado ? '<p class="banner error">El caso está bloqueado por una inconsistencia (RF-008). Resuélvala antes de radicar.</p>' : ""}
    ${
      inc.estado === "RECHAZADA"
        ? `<p class="banner error">El caso fue rechazado. Corrija la documentación y resubsane para volver al flujo.</p>
           ${escribible ? '<div class="acciones"><button type="button" id="resubsanar">Resubsanar caso</button></div>' : ""}`
        : ""
    }
    ${
      !checklistCompleto && !bloqueado
        ? '<p class="banner">Complete el checklist documental antes de radicar (RF-004).</p>'
        : ""
    }
    ${
      puedeRadicar
        ? `<div class="card">
             <h3>Registrar radicación</h3>
             <div class="grid-2">
               <label>Fecha de radicación<input id="fecha-radicacion" type="date" value="${hoyISO()}"></label>
               <label>Número de radicado<input id="numero-radicado" placeholder="Opcional"></label>
               <label>Evidencia (PDF/JPG/PNG)<input id="evidencia-radicacion" type="file" accept="application/pdf,image/jpeg,image/png"></label>
             </div>
             <div class="acciones"><button type="button" id="radicar">Radicar caso</button></div>
             <p class="pista">La radicación requiere evidencia y pasa el caso a TRANSCRITA (RF-010).</p>
           </div>`
        : ""
    }
    ${
      radicaciones.length
        ? `<table>
            <thead><tr><th>Fecha</th><th>Radicado</th><th>Por correo</th><th>Respuesta</th><th>Causal</th><th>Evidencia</th></tr></thead>
            <tbody>
              ${radicaciones
                .map(
                  (r) => `<tr>
                    <td>${esc(r.fecha_radicacion)}</td>
                    <td>${esc(r.numero_radicado || "—")}</td>
                    <td>${r.por_correo ? "Sí" : "No"}</td>
                    <td>${esc(legible(r.respuesta_entidad || "Pendiente"))}</td>
                    <td>${esc(r.causal_rechazo || "—")}</td>
                    <td>${r.evidencia ? `<button type="button" class="secundario" data-evidencia="${r.id}">Ver</button>` : "—"}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">El caso aún no se ha radicado.</p>'
    }
    ${
      pendiente && escribible && ["TRANSCRITA", "COBRADA"].includes(inc.estado)
        ? `<div class="card">
             <h3>Respuesta de la entidad</h3>
             <div class="filtros">
               <label>Respuesta<select id="respuesta-entidad">
                 <option value="">Seleccione…</option>
                 <option value="ACEPTADA">Aceptada (pasa a COBRADA)</option>
                 <option value="PAGADA">Pagada</option>
                 <option value="RECHAZADA">Rechazada</option>
               </select></label>
               <label>Causal del rechazo<input id="causal-rechazo" placeholder="Obligatoria si rechaza"></label>
               <button type="button" id="responder">Registrar respuesta</button>
             </div>
           </div>`
        : ""
    }
    <p id="msg-radicacion" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-radicacion");

  caja.querySelector("#resubsanar")?.addEventListener("click", async () => {
    try {
      const resultado = await ctx.api(`/incapacidades/${ctx.id}/resubsanar/`, {
        method: "POST",
        body: {},
      });
      ctx.avisar(`Caso reabierto en estado ${legible(resultado.estado)}.`);
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  caja.querySelector("#asociar-entidad")?.addEventListener("click", async () => {
    const entidadId = caja.querySelector("#entidad").value;
    if (!entidadId) {
      mensaje.className = "error";
      mensaje.textContent = "Seleccione una entidad.";
      return;
    }
    try {
      await ctx.api(`/incapacidades/${ctx.id}/asociar-entidad/`, {
        method: "POST",
        body: { entidad: Number(entidadId) },
      });
      ctx.avisar("Entidad asociada y plazo de transcripción calculado.");
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.message;
    }
  });

  caja.querySelector("#radicar")?.addEventListener("click", async () => {
    const archivo = caja.querySelector("#evidencia-radicacion")?.files?.[0];
    if (!archivo) {
      mensaje.className = "error";
      mensaje.textContent = "Adjunte la evidencia de la radicación.";
      return;
    }
    const formulario = new FormData();
    formulario.append("incapacidad", ctx.id);
    formulario.append("fecha_radicacion", caja.querySelector("#fecha-radicacion").value);
    formulario.append("numero_radicado", caja.querySelector("#numero-radicado").value);
    formulario.append("evidencia", archivo);
    try {
      await ctx.api("/radicaciones/", { method: "POST", form: formulario });
      ctx.avisar("Caso radicado: el estado pasó a TRANSCRITA.");
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  for (const boton of caja.querySelectorAll("[data-evidencia]")) {
    boton.addEventListener("click", async () => {
      try {
        const blob = await apiBlob(`/radicaciones/${boton.dataset.evidencia}/evidencia/`);
        const url = URL.createObjectURL(blob);
        const modal = document.createElement("div");
        modal.className = "modal-evidencia";
        modal.setAttribute("role", "dialog");
        modal.setAttribute("aria-modal", "true");
        modal.setAttribute("aria-label", "Evidencia de radicación");
        modal.innerHTML = `
          <div class="modal-evidencia__panel">
            <header>
              <strong>Evidencia de radicación</strong>
              <button type="button" class="secundario" data-cerrar-modal>Cerrar</button>
            </header>
            <iframe title="Evidencia de radicación" src="${url}"></iframe>
          </div>`;
        document.body.appendChild(modal);

        const cerrar = () => {
          modal.remove();
          URL.revokeObjectURL(url);
        };
        modal.querySelector("[data-cerrar-modal]").addEventListener("click", cerrar);
        modal.addEventListener("click", (evento) => {
          if (evento.target === modal) cerrar();
        });
        document.addEventListener("keydown", function escapar(evento) {
          if (evento.key === "Escape") {
            cerrar();
            document.removeEventListener("keydown", escapar);
          }
        });
        modal.querySelector("[data-cerrar-modal]").focus();
      } catch (err) {
        mensaje.className = "error";
        mensaje.textContent = err.message;
      }
    });
  }

  caja.querySelector("#responder")?.addEventListener("click", async () => {
    const respuesta = caja.querySelector("#respuesta-entidad").value;
    if (!respuesta) {
      mensaje.className = "error";
      mensaje.textContent = "Seleccione la respuesta de la entidad.";
      return;
    }
    try {
      await ctx.api(`/radicaciones/${pendiente.id}/respuesta/`, {
        method: "POST",
        body: {
          respuesta,
          causal: caja.querySelector("#causal-rechazo").value,
        },
      });
      ctx.avisar(`Respuesta ${legible(respuesta)} registrada.`);
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });
}
