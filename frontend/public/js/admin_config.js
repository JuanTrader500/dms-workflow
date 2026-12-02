import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";
import { esc, lista } from "./caso/util.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL"]);
const contenido = document.getElementById("contenido");
const RESPONSABLES = ["SERTESA", "EPS", "COLABORADOR"];

function avisar(texto, tipo = "exito") {
  const el = document.getElementById("aviso");
  if (!el) return;
  el.textContent = texto;
  el.className = tipo === "error" ? "banner error" : "banner exito";
}

if (yo && contenido) {
  contenido.innerHTML = `
    <section class="card">
      <h2>Parámetros del sistema</h2>
      <p class="pista">Los cambios se aplican sin redeploy y la caché se invalida al guardar (RNF-008).</p>
      <div id="tabla-parametros"><p class="pista">Cargando…</p></div>
    </section>
    <section class="card">
      <h2>Tramos de reconocimiento económico</h2>
      <p class="pista">Porcentaje y responsable por rango de días (RN-013).</p>
      <div id="tabla-tramos"><p class="pista">Cargando…</p></div>
      <h3>Nuevo tramo</h3>
      <div class="filtros">
        <label>Día desde<input id="tramo-desde" type="number" min="1" value="181"></label>
        <label>Día hasta (vacío = sin límite)<input id="tramo-hasta" type="number" min="1"></label>
        <label>Porcentaje<input id="tramo-porcentaje" type="number" min="0" max="100" step="0.01" value="0"></label>
        <label>Responsable<select id="tramo-responsable">${RESPONSABLES.map((r) => `<option value="${r}">${r}</option>`).join("")}</select></label>
        <button type="button" id="crear-tramo">Agregar tramo</button>
      </div>
      <p id="msg-config" class="pista" role="status"></p>
    </section>`;

  const tablaParametros = document.getElementById("tabla-parametros");
  const tablaTramos = document.getElementById("tabla-tramos");
  const mensaje = document.getElementById("msg-config");

  async function cargarParametros() {
    const parametros = lista(await api("/config/parametros/"));
    tablaParametros.innerHTML = parametros.length
      ? `<table>
          <thead><tr><th>Clave</th><th>Valor</th><th>Descripción</th><th></th></tr></thead>
          <tbody>
            ${parametros
              .map(
                (p) => `<tr>
                  <td><code>${esc(p.clave)}</code></td>
                  <td><input data-parametro="${p.id}" value="${esc(p.valor)}"></td>
                  <td class="pista">${esc(p.descripcion)}</td>
                  <td><button type="button" class="secundario" data-guardar-parametro="${p.id}">Guardar</button></td>
                </tr>`,
              )
              .join("")}
          </tbody>
        </table>`
      : '<p class="banner">Sin parámetros.</p>';

    for (const boton of tablaParametros.querySelectorAll("[data-guardar-parametro]")) {
      boton.addEventListener("click", async () => {
        const id = boton.dataset.guardarParametro;
        const valor = tablaParametros.querySelector(`[data-parametro="${id}"]`).value;
        try {
          await api(`/config/parametros/${id}/`, {
            method: "PATCH",
            body: { valor },
          });
          avisar("Parámetro actualizado.");
          await cargarParametros();
        } catch (err) {
          mensaje.className = "error";
          mensaje.textContent = err.datos?.detalle || err.message;
        }
      });
    }
  }

  async function cargarTramos() {
    const tramos = lista(await api("/config/reconocimiento/"));
    tablaTramos.innerHTML = tramos.length
      ? `<table>
          <thead><tr><th>Desde</th><th>Hasta</th><th>%</th><th>Responsable</th><th></th></tr></thead>
          <tbody>
            ${tramos
              .map(
                (t) => `<tr>
                  <td>${t.dia_desde}</td>
                  <td>${t.dia_hasta ?? "∞"}</td>
                  <td><input data-tramo-pct="${t.id}" type="number" min="0" max="100" step="0.01" value="${esc(t.porcentaje)}"></td>
                  <td><select data-tramo-resp="${t.id}">${RESPONSABLES.map((r) => `<option value="${r}"${r === t.responsable ? " selected" : ""}>${r}</option>`).join("")}</select></td>
                  <td>
                    <button type="button" class="secundario" data-guardar-tramo="${t.id}">Guardar</button>
                    <button type="button" class="secundario" data-borrar-tramo="${t.id}">Eliminar</button>
                  </td>
                </tr>`,
              )
              .join("")}
          </tbody>
        </table>`
      : '<p class="banner">Sin tramos: se usarán los de RN-013 por defecto.</p>';

    for (const boton of tablaTramos.querySelectorAll("[data-guardar-tramo]")) {
      boton.addEventListener("click", async () => {
        const id = boton.dataset.guardarTramo;
        try {
          await api(`/config/reconocimiento/${id}/`, {
            method: "PATCH",
            body: {
              porcentaje: tablaTramos.querySelector(`[data-tramo-pct="${id}"]`).value,
              responsable: tablaTramos.querySelector(`[data-tramo-resp="${id}"]`).value,
            },
          });
          avisar("Tramo actualizado.");
          await cargarTramos();
        } catch (err) {
          mensaje.className = "error";
          mensaje.textContent = err.datos?.detalle || err.message;
        }
      });
    }

    for (const boton of tablaTramos.querySelectorAll("[data-borrar-tramo]")) {
      boton.addEventListener("click", async () => {
        try {
          await api(`/config/reconocimiento/${boton.dataset.borrarTramo}/`, {
            method: "DELETE",
          });
          avisar("Tramo eliminado.");
          await cargarTramos();
        } catch (err) {
          mensaje.className = "error";
          mensaje.textContent = err.datos?.detalle || err.message;
        }
      });
    }
  }

  document.getElementById("crear-tramo")?.addEventListener("click", async () => {
    try {
      await api("/config/reconocimiento/", {
        method: "POST",
        body: {
          dia_desde: Number(document.getElementById("tramo-desde").value),
          dia_hasta: document.getElementById("tramo-hasta").value
            ? Number(document.getElementById("tramo-hasta").value)
            : null,
          porcentaje: document.getElementById("tramo-porcentaje").value,
          responsable: document.getElementById("tramo-responsable").value,
        },
      });
      avisar("Tramo creado.");
      await cargarTramos();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  await cargarParametros();
  await cargarTramos();
}
