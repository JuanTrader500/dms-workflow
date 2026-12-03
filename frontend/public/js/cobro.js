import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";
import { esc, legible, lista, puedeEscribir } from "./caso/util.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL", "CARTERA"]);
const contenido = document.getElementById("contenido");
const ESTADOS_CASO = ["TRANSCRITA", "COBRADA", "PAGADA"];

function avisar(texto, tipo = "exito") {
  const el = document.getElementById("aviso");
  if (!el) return;
  el.textContent = texto;
  el.className = tipo === "error" ? "banner error" : "banner exito";
}

if (yo && contenido) {
  const escribible = puedeEscribir(yo, ["AUXILIAR_ADMIN_PERSONAL", "CARTERA"]);
  contenido.innerHTML = `
    <section class="card">
      <h2>Casos en cobro</h2>
      <p class="pista">Seguimiento semanal y cierre de pago.</p>
      <div id="tabla-casos"><p class="pista">Cargando…</p></div>
    </section>
    ${
      escribible
        ? `<section class="card">
             <h2>Registrar seguimiento</h2>
             <div class="filtros">
               <label>Caso<select id="caso-cobro"><option value="">Seleccione…</option></select></label>
               <label>Estado<select id="estado-cobro">
                 <option value="EN_GESTION">En gestión</option>
                 <option value="PENDIENTE">Pendiente</option>
                 <option value="PAGADO">Pagado (cierra el caso)</option>
               </select></label>
               <label>Saldo adeudado<input id="saldo-cobro" type="number" min="0" step="0.01" value="0"></label>
               <label>Evidencia<input id="evidencia-cobro" type="file" accept="application/pdf,image/jpeg,image/png"></label>
               <button type="button" id="guardar-seguimiento">Guardar seguimiento</button>
             </div>
             <p id="msg-cobro" class="pista" role="status"></p>
           </section>`
        : ""
    }
    <section class="card">
      <h2>Seguimientos recientes</h2>
      <div id="tabla-seguimientos"><p class="pista">Cargando…</p></div>
    </section>`;

  const casosCaja = document.getElementById("tabla-casos");
  const seguimientosCaja = document.getElementById("tabla-seguimientos");
  const mensaje = document.getElementById("msg-cobro");
  let casos = [];

  async function cargarCasos() {
    const respuestas = await Promise.all(
      ESTADOS_CASO.map((estado) =>
        api(`/incapacidades/?estado=${estado}`).catch(() => ({ results: [] })),
      ),
    );
    casos = respuestas.flatMap((r) => lista(r));
    const unicos = new Map(casos.map((caso) => [caso.id, caso]));
    casos = [...unicos.values()];

    casosCaja.innerHTML = casos.length
      ? `<table>
          <thead><tr><th>Caso</th><th>Colaborador</th><th>Entidad</th><th>Inicio del cobro</th><th>Estado</th></tr></thead>
          <tbody>
            ${casos
              .map(
                (caso) => `<tr>
                  <td><a href="caso_detalle.html?id=${caso.id}">#${caso.id}</a></td>
                  <td>${esc(caso.colaborador_nombre)}</td>
                  <td>${esc(caso.entidad_nombre ?? "—")}</td>
                  <td>${esc(caso.fecha_inicio_cobro ?? "—")}</td>
                  <td><span class="etiqueta estado-${esc(caso.estado)}">${esc(legible(caso.estado))}</span></td>
                </tr>`,
              )
              .join("")}
          </tbody>
        </table>`
      : '<p class="banner">No hay casos en cobro.</p>';

    const selector = document.getElementById("caso-cobro");
    if (selector) {
      selector.innerHTML =
        '<option value="">Seleccione…</option>' +
        casos
          .map(
            (caso) =>
              `<option value="${caso.id}">#${caso.id} · ${esc(caso.colaborador_nombre)} (${esc(legible(caso.estado))})</option>`,
          )
          .join("");
    }
  }

  async function cargarSeguimientos() {
    try {
      const seguimientos = lista(await api("/seguimientos-cobro/"));
      seguimientosCaja.innerHTML = seguimientos.length
        ? `<table>
            <thead><tr><th>Fecha</th><th>Caso</th><th>Estado</th><th>Saldo</th></tr></thead>
            <tbody>
              ${seguimientos
                .map(
                  (s) => `<tr>
                    <td>${esc(s.fecha)}</td>
                    <td><a href="caso_detalle.html?id=${s.incapacidad}">#${s.incapacidad}</a></td>
                    <td>${esc(legible(s.estado))}</td>
                    <td>${Number(s.saldo_adeudado).toLocaleString("es-CO", { minimumFractionDigits: 2 })}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>`
        : '<p class="banner">Sin seguimientos registrados.</p>';
    } catch (err) {
      seguimientosCaja.innerHTML = `<p class="banner error">${esc(err.message)}</p>`;
    }
  }

  document.getElementById("guardar-seguimiento")?.addEventListener("click", async () => {
    const casoId = document.getElementById("caso-cobro").value;
    if (!casoId) {
      mensaje.className = "error";
      mensaje.textContent = "Seleccione un caso.";
      return;
    }
    const formulario = new FormData();
    formulario.append("incapacidad", casoId);
    formulario.append("estado", document.getElementById("estado-cobro").value);
    formulario.append("saldo", document.getElementById("saldo-cobro").value || "0");
    const archivo = document.getElementById("evidencia-cobro").files?.[0];
    if (archivo) formulario.append("evidencia", archivo);
    try {
      await api("/seguimientos-cobro/", { method: "POST", form: formulario });
      avisar("Seguimiento de cobro registrado.");
      await cargarCasos();
      await cargarSeguimientos();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.datos?.detalle || err.message;
    }
  });

  await cargarCasos();
  await cargarSeguimientos();
}
