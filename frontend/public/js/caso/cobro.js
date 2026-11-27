// Panel de reconocimiento económico. Propiedad del Frente E.
import { dinero, esc, legible, puedeEscribir } from "./util.js";

export function montarCobro(caja, ctx) {
  if (!caja) return;
  const reconocimiento = ctx.reconocimiento;
  const lineas = reconocimiento?.desglose ?? [];
  const escribible = puedeEscribir(ctx.usuario);

  caja.innerHTML = `
    <h2>Reconocimiento económico</h2>
    ${
      lineas.length
        ? `<table>
            <thead><tr><th>Días</th><th>Días del tramo</th><th>%</th><th>Responsable</th><th>Valor</th></tr></thead>
            <tbody>
              ${lineas
                .map(
                  (l) => `<tr>
                    <td>${l.dia_desde}–${l.dia_hasta}</td>
                    <td>${l.dias}</td>
                    <td>${esc(l.porcentaje)}%</td>
                    <td>${esc(legible(l.responsable))}</td>
                    <td>${dinero(l.valor)}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>
          <p class="pista">IBC: ${dinero(reconocimiento.ibc)} · Tramos editables (RNF-008).</p>`
        : '<p class="banner">Sin reconocimiento económico calculado.</p>'
    }
    ${
      escribible
        ? `<div class="filtros">
             <label>IBC para calcular valores<input id="ibc" type="number" min="0" step="0.01" value="${esc(reconocimiento?.ibc ?? "")}"></label>
             <button type="button" id="calcular-reconocimiento">${lineas.length ? "Recalcular" : "Calcular reconocimiento"}</button>
           </div>`
        : ""
    }
    <p id="msg-cobro" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-cobro");
  caja.querySelector("#calcular-reconocimiento")?.addEventListener("click", async () => {
    const ibc = caja.querySelector("#ibc").value;
    try {
      await ctx.api(`/incapacidades/${ctx.id}/reconocimiento/`, {
        method: "POST",
        body: { ibc },
      });
      ctx.avisar("Reconocimiento económico calculado con los tramos vigentes.");
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });
}
