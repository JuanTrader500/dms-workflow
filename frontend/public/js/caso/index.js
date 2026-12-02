// Orquestador del detalle del caso (Fase 2, F2-01..F2-04).
import { api } from "../api.js";
import { requerirSesion } from "../guard.js";
import { montarAuditoria } from "./auditoria.js";
import { montarChecklist } from "./checklist.js";
import { montarCobro } from "./cobro.js";
import { montarDocumentos } from "./documentos.js";
import { montarIA } from "./ia.js";
import { montarRadicacion } from "./radicacion.js";
import { montarRehabilitacion } from "./rehabilitacion.js";
import { esc, legible, lista } from "./util.js";

const ROLES_AUDITORIA = [
  "AUXILIAR_ADMIN_PERSONAL",
  "LIDER",
  "CARTERA",
  "JURIDICA",
  "GESTION_DOCUMENTAL",
];

const yo = await requerirSesion(null);
const contenido = document.getElementById("contenido");
const id = new URLSearchParams(location.search).get("id");

function avisar(texto, tipo = "exito") {
  const elemento = document.getElementById("aviso");
  if (!elemento) return;
  elemento.textContent = texto;
  elemento.className = tipo === "error" ? "banner error" : "banner exito";
  elemento.classList.remove("oculto");
  clearTimeout(avisar.temporizador);
  avisar.temporizador = setTimeout(() => elemento.classList.add("oculto"), 6000);
}

const ctx = {
  id,
  usuario: yo,
  api,
  avisar,
  recargar: () => cargar(),
};

function cabecera(incapacidad) {
  const filas = [
    ["Colaborador", `${incapacidad.colaborador_nombre} (${incapacidad.colaborador_identificacion})`],
    ["Tipo de caso", legible(incapacidad.tipo_caso)],
    ["Canal", legible(incapacidad.canal)],
    ["Inicio / fin", `${incapacidad.fecha_inicio} / ${incapacidad.fecha_fin ?? "—"}`],
    ["Días", incapacidad.dias_incapacidad ?? "—"],
    ["Entidad", incapacidad.entidad_nombre ?? "Sin asociar"],
    ["Límite de transcripción", incapacidad.fecha_limite_transcripcion ?? "—"],
    ["Remisión tardía", incapacidad.remision_tardia ? "Sí (RN-003)" : "No"],
  ];
  return `
    <section class="card detalle-cabecera">
      <div class="fila">
        <div>
          <p class="pista"><a href="casos.html">← Volver a casos</a></p>
          <h2>Caso #${incapacidad.id} · ${esc(incapacidad.colaborador_nombre)}</h2>
        </div>
        <div class="fila">
          <span class="etiqueta estado-${esc(incapacidad.estado)}">${esc(legible(incapacidad.estado))}</span>
          ${
            incapacidad.estado === "PAGADA"
              ? '<button type="button" class="secundario" id="archivar-caso">Archivar y destruir clínicos</button>'
              : ""
          }
        </div>
      </div>
      <table>
        <tbody>
          ${filas
            .map(
              ([rotulo, valor]) =>
                `<tr><th>${rotulo}</th><td>${esc(valor)}</td></tr>`,
            )
            .join("")}
        </tbody>
      </table>
    </section>`;
}

async function cargar() {
  if (!yo || !contenido) return;
  if (!id || !/^\d+$/.test(id)) {
    contenido.innerHTML = '<p class="banner error">Falta el identificador del caso en la URL.</p>';
    return;
  }
  contenido.innerHTML = '<p class="pista">Cargando caso…</p>';

  const seguro = (promesa, defecto) => promesa.catch(() => defecto);

  try {
    const [incapacidad, documentos, datos, radicaciones, estadoIA] = await Promise.all([
      api(`/incapacidades/${id}/`),
      seguro(api(`/documentos/?incapacidad=${id}`), []),
      seguro(api(`/datos-extraidos/?incapacidad=${id}`), []),
      seguro(api(`/radicaciones/?incapacidad=${id}`), []),
      seguro(api("/ia/estado/"), null),
    ]);
    const entidades = lista(await seguro(api("/entidades/"), []));
    let reconocimiento = null;
    try {
      reconocimiento = await api(`/incapacidades/${id}/reconocimiento/`);
    } catch (err) {
      if (err.estado !== 404) throw err;
    }

    Object.assign(ctx, {
      incapacidad,
      documentos: lista(documentos),
      datos: lista(datos),
      radicaciones: lista(radicaciones),
      estadoIA,
      entidades,
      reconocimiento,
    });

    const verAuditoria = ROLES_AUDITORIA.includes(yo.rol);
    contenido.innerHTML = `
      ${cabecera(incapacidad)}
      <div class="grid-2">
        <section class="card" data-panel="checklist"></section>
        <section class="card" data-panel="documentos"></section>
      </div>
      <section class="card" data-panel="ia"></section>
      <section class="card" data-panel="radicacion"></section>
      <section class="card" data-panel="cobro"></section>
      <section class="card oculto" data-panel="rehabilitacion"></section>
      ${verAuditoria ? '<section class="card" data-panel="auditoria"></section>' : ""}`;

    const panel = (nombre) => contenido.querySelector(`[data-panel="${nombre}"]`);
    montarChecklist(panel("checklist"), ctx);
    montarDocumentos(panel("documentos"), ctx);
    montarIA(panel("ia"), ctx);
    montarRadicacion(panel("radicacion"), ctx);
    montarCobro(panel("cobro"), ctx);
    montarRehabilitacion(panel("rehabilitacion"), ctx);
    if (verAuditoria) await montarAuditoria(panel("auditoria"), ctx);

    contenido.querySelector("#archivar-caso")?.addEventListener("click", async () => {
      if (!window.confirm("Se archivarán y destruirán los documentos clínicos. ¿Continuar?")) {
        return;
      }
      try {
        const resultado = await api(`/incapacidades/${id}/archivar/`, {
          method: "POST",
          body: {},
        });
        avisar(`Caso archivado. Documentos clínicos destruidos: ${resultado.documentos_destruidos}.`);
        await cargar();
      } catch (err) {
        avisar(err.datos?.detalle || err.message, "error");
      }
    });
  } catch (err) {
    contenido.innerHTML = `<p class="banner error">${esc(err.datos?.detalle || err.message)}</p>`;
  }
}

await cargar();
