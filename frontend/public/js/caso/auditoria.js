// Línea de tiempo de auditoría del caso (RF-024).
import { esc, legible, lista } from "./util.js";

export async function montarAuditoria(caja, ctx) {
  if (!caja) return;
  caja.innerHTML = '<h2>Línea de tiempo</h2><p class="pista">Cargando auditoría…</p>';
  try {
    const eventos = lista(await ctx.api(`/auditoria/?incapacidad=${ctx.id}`));
    caja.innerHTML = `
      <h2>Línea de tiempo</h2>
      ${
        eventos.length
          ? `<table>
              <thead><tr><th>Fecha</th><th>Acción</th><th>Usuario</th><th>Detalle</th></tr></thead>
              <tbody>
                ${eventos
                  .map(
                    (e) => `<tr>
                      <td>${esc(new Date(e.timestamp).toLocaleString("es-CO"))}</td>
                      <td>${esc(legible(e.accion))}</td>
                      <td>${e.usuario ?? "Sistema"}</td>
                      <td><code>${esc(JSON.stringify(e.detalle ?? {}))}</code></td>
                    </tr>`,
                  )
                  .join("")}
              </tbody>
            </table>`
          : '<p class="banner">Sin eventos de auditoría.</p>'
      }`;
  } catch (err) {
    caja.innerHTML = `<h2>Línea de tiempo</h2><p class="banner error">${esc(err.message)}</p>`;
  }
}
