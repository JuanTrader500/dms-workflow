import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";
import { esc, lista, puedeEscribir } from "./caso/util.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL", "LIDER"]);
const contenido = document.getElementById("contenido");

function periodoActual() {
  return new Date().toISOString().slice(0, 7);
}

function avisar(texto, tipo = "exito") {
  const el = document.getElementById("aviso");
  if (!el) return;
  el.textContent = texto;
  el.className = tipo === "error" ? "banner error" : "banner exito";
}

if (yo && contenido) {
  const escribible = puedeEscribir(yo);
  contenido.innerHTML = `
    ${
      escribible
        ? `<section class="card">
             <h2>Generar reporte de ausentismo</h2>
             <p class="pista">Casos que tocan el mes seleccionado. Exporta CSV sin datos clínicos.</p>
             <div class="filtros">
               <label>Periodo<input id="periodo-reporte" type="month" value="${periodoActual()}"></label>
               <button type="button" id="generar-reporte">Generar reporte</button>
             </div>
             <p id="msg-reporte" class="pista" role="status"></p>
           </section>`
        : ""
    }
    <section class="card">
      <h2>Reportes</h2>
      <div id="tabla-reportes"><p class="pista">Cargando…</p></div>
    </section>`;

  const tabla = document.getElementById("tabla-reportes");
  const mensaje = document.getElementById("msg-reporte");

  async function descargar(id, nombre) {
    try {
      const datos = await api(`/reportes-ausentismo/${id}/contenido/`);
      const blob = new Blob([datos.contenido], { type: "text/csv;charset=utf-8" });
      const enlace = document.createElement("a");
      enlace.href = URL.createObjectURL(blob);
      enlace.download = datos.nombre || nombre;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      URL.revokeObjectURL(enlace.href);
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.message;
    }
  }

  async function cargar() {
    try {
      const reportes = lista(await api("/reportes-ausentismo/"));
      tabla.innerHTML = reportes.length
        ? `<table>
            <thead><tr><th>Periodo</th><th>Generado</th><th>Enviado SG-SST</th><th>Acciones</th></tr></thead>
            <tbody>
              ${reportes
                .map(
                  (r) => `<tr>
                    <td>${esc(r.periodo)}</td>
                    <td>${esc(new Date(r.fecha_generacion).toLocaleString("es-CO"))}</td>
                    <td>${r.enviado_sgsst ? '<span class="etiqueta ok">Sí</span>' : '<span class="etiqueta">No</span>'}</td>
                    <td>
                      <button type="button" class="secundario" data-descargar="${r.id}" data-nombre="ausentismo-${esc(r.periodo)}.csv">Descargar</button>
                      ${escribible && !r.enviado_sgsst ? `<button type="button" class="secundario" data-enviar="${r.id}">Enviar</button>` : ""}
                    </td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">Sin reportes generados.</p>';

      for (const boton of tabla.querySelectorAll("[data-descargar]")) {
        boton.addEventListener("click", () =>
          descargar(boton.dataset.descargar, boton.dataset.nombre),
        );
      }
      for (const boton of tabla.querySelectorAll("[data-enviar]")) {
        boton.addEventListener("click", async () => {
          try {
            await api(`/reportes-ausentismo/${boton.dataset.enviar}/enviar/`, {
              method: "POST",
              body: {},
            });
            avisar("Reporte enviado al SG-SST.");
            await cargar();
          } catch (err) {
            mensaje.className = "error";
            mensaje.textContent = err.datos?.detalle || err.message;
          }
        });
      }
    } catch (err) {
      tabla.innerHTML = `<p class="banner error">${esc(err.message)}</p>`;
    }
  }

  document.getElementById("generar-reporte")?.addEventListener("click", async () => {
    try {
      await api("/reportes-ausentismo/", {
        method: "POST",
        body: { periodo: document.getElementById("periodo-reporte").value },
      });
      avisar("Reporte generado.");
      await cargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  await cargar();
}
