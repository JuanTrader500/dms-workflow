// Panel de concepto de rehabilitación (RF-015, RN-014).
import { esc, hoyISO, legible, puedeEscribir } from "./util.js";

export function montarRehabilitacion(caja, ctx) {
  if (!caja) return;
  const incapacidad = ctx.incapacidad;
  const concepto = incapacidad.concepto_rehabilitacion;
  const dias = incapacidad.dias_incapacidad ?? 0;
  if (!concepto && dias < 90) {
    caja.classList.add("oculto");
    return;
  }
  caja.classList.remove("oculto");
  const escribible = puedeEscribir(ctx.usuario);

  caja.innerHTML = `
    <h2>Concepto de rehabilitación</h2>
    ${
      concepto
        ? `<table>
            <tbody>
              <tr><th>Resultado</th><td>${esc(legible(concepto.resultado))}</td></tr>
              <tr><th>Fecha de emisión</th><td>${esc(concepto.fecha_emision)}</td></tr>
              <tr><th>Remisión al AFP</th><td>${esc(concepto.fecha_remision_afp ?? "No aplica")}</td></tr>
            </tbody>
          </table>`
        : `<p class="banner">La incapacidad alcanzó ${dias} días y aún no tiene concepto de rehabilitación (RN-014).</p>`
    }
    ${
      escribible
        ? `<div class="filtros">
             <label>Fecha de emisión<input id="fecha-concepto" type="date" value="${hoyISO()}"></label>
             <label>Resultado<select id="resultado-concepto">
               <option value="FAVORABLE">Favorable</option>
               <option value="DESFAVORABLE">Desfavorable</option>
             </select></label>
             <button type="button" id="guardar-concepto">${concepto ? "Actualizar concepto" : "Registrar concepto"}</button>
           </div>`
        : ""
    }
    <p id="msg-rehabilitacion" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-rehabilitacion");
  caja.querySelector("#guardar-concepto")?.addEventListener("click", async () => {
    try {
      await ctx.api(`/incapacidades/${ctx.id}/concepto-rehabilitacion/`, {
        method: "POST",
        body: {
          fecha_emision: caja.querySelector("#fecha-concepto").value,
          resultado: caja.querySelector("#resultado-concepto").value,
        },
      });
      ctx.avisar("Concepto de rehabilitación registrado.");
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });
}
