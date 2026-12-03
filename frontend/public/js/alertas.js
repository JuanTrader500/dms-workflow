import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";
import { esc, legible, lista, puedeEscribir } from "./caso/util.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL", "LIDER"]);
const contenido = document.getElementById("contenido");

function avisar(texto, tipo = "exito") {
  const el = document.getElementById("aviso");
  if (!el) return;
  el.textContent = texto;
  el.className = tipo === "error" ? "banner error" : "banner exito";
}

if (yo && contenido) {
  const escribible = puedeEscribir(yo);
  contenido.innerHTML = `
    <div class="grid-2">
      <section class="card">
        <h2>Alertas de plazo</h2>
        <p class="pista">Vencimientos de transcripción, umbrales de días y rehabilitación.</p>
        <div id="tabla-alertas"><p class="pista">Cargando…</p></div>
      </section>
      <section class="card">
        <h2>Notificaciones</h2>
        <p class="pista">Avisos en sistema para su usuario.</p>
        <div id="tabla-notificaciones"><p class="pista">Cargando…</p></div>
      </section>
    </div>
    <p id="msg-alertas" class="pista" role="status"></p>`;

  const alertasCaja = document.getElementById("tabla-alertas");
  const notificacionesCaja = document.getElementById("tabla-notificaciones");
  const mensaje = document.getElementById("msg-alertas");

  async function cargarAlertas() {
    try {
      const alertas = lista(await api("/alertas/?atendida=false"));
      alertasCaja.innerHTML = alertas.length
        ? `<table>
            <thead><tr><th>Caso</th><th>Tipo</th><th>Umbral</th><th>Mensaje</th><th></th></tr></thead>
            <tbody>
              ${alertas
                .map(
                  (a) => `<tr>
                    <td><a href="caso_detalle.html?id=${a.incapacidad}">#${a.incapacidad}</a></td>
                    <td>${esc(legible(a.tipo))}</td>
                    <td>${esc(a.umbral_dias ?? "—")}</td>
                    <td>${esc(a.mensaje || "—")}</td>
                    <td>${escribible ? `<button type="button" class="secundario" data-atender="${a.id}">Atender</button>` : "—"}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">No hay alertas abiertas.</p>';

      for (const boton of alertasCaja.querySelectorAll("[data-atender]")) {
        boton.addEventListener("click", async () => {
          try {
            await api(`/alertas/${boton.dataset.atender}/`, {
              method: "PATCH",
              body: { atendida: true },
            });
            avisar("Alerta marcada como atendida.");
            await cargarAlertas();
          } catch (err) {
            mensaje.className = "error";
            mensaje.textContent = err.message;
          }
        });
      }
    } catch (err) {
      alertasCaja.innerHTML = `<p class="banner error">${esc(err.message)}</p>`;
    }
  }

  async function cargarNotificaciones() {
    try {
      const notificaciones = lista(await api("/notificaciones/"));
      notificacionesCaja.innerHTML = notificaciones.length
        ? `<table>
            <thead><tr><th>Mensaje</th><th>Estado</th><th></th></tr></thead>
            <tbody>
              ${notificaciones
                .map(
                  (n) => `<tr>
                    <td>${n.incapacidad ? `<a href="caso_detalle.html?id=${n.incapacidad}">#${n.incapacidad}</a> · ` : ""}${esc(n.mensaje)}</td>
                    <td>${n.leida ? '<span class="etiqueta">Leída</span>' : '<span class="etiqueta alerta">Nueva</span>'}</td>
                    <td>${!n.leida ? `<button type="button" class="secundario" data-leer="${n.id}">Marcar leída</button>` : "—"}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">Sin notificaciones.</p>';

      for (const boton of notificacionesCaja.querySelectorAll("[data-leer]")) {
        boton.addEventListener("click", async () => {
          try {
            await api(`/notificaciones/${boton.dataset.leer}/leer/`, {
              method: "POST",
              body: {},
            });
            await cargarNotificaciones();
          } catch (err) {
            mensaje.className = "error";
            mensaje.textContent = err.message;
          }
        });
      }
    } catch (err) {
      notificacionesCaja.innerHTML = `<p class="banner error">${esc(err.message)}</p>`;
    }
  }

  await cargarAlertas();
  await cargarNotificaciones();
}
