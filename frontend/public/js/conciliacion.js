import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";
import { dinero, esc, lista, puedeEscribir } from "./caso/util.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL", "CONTABILIDAD"]);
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
  const escribible = puedeEscribir(yo, ["AUXILIAR_ADMIN_PERSONAL", "CONTABILIDAD"]);
  contenido.innerHTML = `
    ${
      escribible
        ? `<section class="card">
             <h2>Conciliar consignaciones</h2>
             <p class="pista">Una línea por consignación: <code>identificacion,valor[,entidad_id]</code>. Los casos pagados del periodo se cruzan por identificación y entidad.</p>
             <div class="filtros">
               <label>Periodo<input id="periodo-conciliacion" type="month" value="${periodoActual()}"></label>
             </div>
             <label>Consignaciones<textarea id="valores-conciliacion" rows="5" placeholder="1000000001,300000&#10;1000000002,150000,1"></textarea></label>
             <div class="acciones"><button type="button" id="conciliar">Conciliar</button></div>
             <p id="msg-conciliacion" class="pista" role="status"></p>
           </section>`
        : ""
    }
    <section class="card">
      <h2>Conciliaciones del periodo</h2>
      <div id="tabla-conciliaciones"><p class="pista">Cargando…</p></div>
    </section>`;

  const tabla = document.getElementById("tabla-conciliaciones");
  const mensaje = document.getElementById("msg-conciliacion");

  async function cargar() {
    const periodo = document.getElementById("periodo-conciliacion")?.value || periodoActual();
    try {
      const registros = lista(await api(`/conciliaciones/?periodo=${periodo}`));
      tabla.innerHTML = registros.length
        ? `<table>
            <thead><tr><th>Valor</th><th>Entidad</th><th>Estado</th><th>Casos vinculados</th></tr></thead>
            <tbody>
              ${registros
                .map(
                  (r) => `<tr>
                    <td>${dinero(r.valor_consignado)}</td>
                    <td>${esc(r.entidad_nombre ?? "—")}</td>
                    <td>${r.identificado ? '<span class="etiqueta ok">Identificada</span>' : r.pendiente_identificar ? '<span class="etiqueta alerta">Pendiente por identificar</span>' : "—"}</td>
                    <td>${(r.incapacidades ?? []).map((id) => `<a href="caso_detalle.html?id=${id}">#${id}</a>`).join(" ") || "—"}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">Sin conciliaciones para el periodo.</p>';
    } catch (err) {
      tabla.innerHTML = `<p class="banner error">${esc(err.message)}</p>`;
    }
  }

  document.getElementById("conciliar")?.addEventListener("click", async () => {
    const lineas = document
      .getElementById("valores-conciliacion")
      .value.split("\n")
      .map((linea) => linea.trim())
      .filter(Boolean);
    const valores = lineas.map((linea) => {
      const partes = linea.split(",").map((parte) => parte.trim());
      return {
        identificacion: partes[0] || "",
        valor: partes[1] || partes[0],
        entidad: partes[2] || null,
      };
    });
    if (!valores.length) {
      mensaje.className = "error";
      mensaje.textContent = "Registre al menos una consignación.";
      return;
    }
    try {
      await api("/conciliaciones/", {
        method: "POST",
        body: {
          periodo: document.getElementById("periodo-conciliacion").value,
          valores,
        },
      });
      avisar("Consignaciones conciliadas.");
      await cargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  document.getElementById("periodo-conciliacion")?.addEventListener("change", cargar);
  await cargar();
}
