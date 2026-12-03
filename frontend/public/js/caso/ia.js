// Panel de validación de IA lado a lado (datos extraídos vs. registrados). Frente C.
import { esc, legible, puedeEscribir } from "./util.js";

const FILAS = [
  ["nombre_colaborador", "Nombre", (inc) => inc.colaborador_nombre],
  ["numero_identificacion", "Identificación", (inc) => inc.colaborador_identificacion],
  ["fecha_inicio", "Fecha de inicio", (inc) => inc.fecha_inicio],
  ["fecha_fin", "Fecha de fin", (inc) => inc.fecha_fin],
  ["dias_incapacidad", "Días", (inc) => inc.dias_incapacidad],
  ["entidad_emisora", "Entidad emisora", (inc) => inc.entidad_nombre],
];

const CAMPOS_DISCREPANCIA = {
  nombre: "nombre_colaborador",
  identificacion: "numero_identificacion",
  fecha_inicio: "fecha_inicio",
  fecha_fin: "fecha_fin",
  dias: "dias_incapacidad",
  dias_coherencia: "dias_incapacidad",
  entidad: "entidad_emisora",
};

function valoresExtraidos(datos) {
  const valores = {};
  for (const [campo] of FILAS) {
    const valor = datos[campo];
    if (valor !== null && valor !== undefined && valor !== "") valores[campo] = valor;
  }
  return valores;
}

function claseEstado(estado) {
  if (estado === "VALIDADO" || estado === "CONFIRMADO_MANUAL") return " ok";
  if (estado === "EN_REVISION" || estado === "VERIFICACION_MANUAL") return " alerta";
  return "";
}

function tarjeta(datos, ctx, escribible) {
  const discrepancias = datos.discrepancias ?? [];
  const camposConDiscrepancia = new Set(
    discrepancias.map((d) => CAMPOS_DISCREPANCIA[d.campo]).filter(Boolean),
  );
  const resoluble =
    escribible && (datos.estado === "EN_REVISION" || datos.estado === "VERIFICACION_MANUAL");

  return `
    <article class="bloque-ia">
      <header class="fila">
        <h3>Documento #${datos.documento}</h3>
        <span class="etiqueta${claseEstado(datos.estado)}">${esc(legible(datos.estado))}</span>
        <span class="pista">Confianza ${Number(datos.confianza ?? 0).toFixed(2)}</span>
      </header>
      <table>
        <thead><tr><th>Campo</th><th>Registrado</th><th>Extraído por IA</th><th></th></tr></thead>
        <tbody>
          ${FILAS.map(([campo, rotulo, registrado]) => {
            const marcado = camposConDiscrepancia.has(campo);
            return `<tr class="${marcado ? "resaltado" : ""}">
              <td>${rotulo}</td>
              <td>${esc(registrado(ctx.incapacidad) ?? "—")}</td>
              <td>${esc(datos[campo] ?? "—")}</td>
              <td>${marcado ? '<span class="etiqueta alerta">No coincide</span>' : ""}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
      ${
        discrepancias.length
          ? `<ul class="lista-discrepancias">${discrepancias
              .map(
                (d) =>
                  `<li class="discrepancia"><strong>${esc(legible(d.campo))}</strong>: registrado ${esc(d.registrado)} / extraído ${esc(d.extraido)} — ${esc(d.motivo)}</li>`,
              )
              .join("")}</ul>`
          : '<p class="exito">Sin discrepancias operativas.</p>'
      }
      ${
        resoluble
          ? `<div class="acciones">
               <button type="button" data-corregir="${datos.id}">Corregir registro con lo extraído</button>
               <button type="button" class="secundario" data-erroneo="${datos.id}">Marcar extracción errónea</button>
             </div>`
          : datos.estado === "CONFIRMADO_MANUAL"
            ? '<p class="pista">Confirmado manualmente por un auxiliar.</p>'
            : ""
      }
    </article>`;
}

export function montarIA(caja, ctx) {
  if (!caja) return;
  if (!ctx.estadoIA) {
    caja.innerHTML = `
      <h2>Validación de IA</h2>
      <p class="banner">Su rol no tiene permiso para consultar el estado de la IA.</p>`;
    return;
  }
  const estado = ctx.estadoIA ?? {};
  const datos = ctx.datos ?? [];
  const escribible = puedeEscribir(ctx.usuario);
  const manual = !estado.disponible || estado.modo_manual;

  caja.innerHTML = `
    <h2>Validación de IA</h2>
    ${
      manual
        ? `<p class="banner error">Modo manual: la IA no está disponible o se agotó el cupo diario.
             Los datos registrados se conservan; resuelva la validación manualmente.</p>`
        : `<p class="pista">Proveedor: ${esc(estado.proveedor ?? "—")} ·
             uso de hoy: ${esc(estado.usados_hoy ?? 0)}/${esc(estado.limite ?? "—")}</p>`
    }
    ${
      datos.length
        ? datos.map((d) => tarjeta(d, ctx, escribible)).join("")
        : '<p class="banner">Sin extracción de IA para este caso. Cargue el certificado y ejecute “Extraer con IA”.</p>'
    }
    <p id="msg-ia" class="pista" role="status"></p>`;

  const mensaje = caja.querySelector("#msg-ia");

  async function resolver(id, accion, valores = {}) {
    try {
      await ctx.api(`/datos-extraidos/${id}/resolver-discrepancia/`, {
        method: "POST",
        body: { accion, valores },
      });
      ctx.avisar(
        accion === "corregir_registro"
          ? "Registro corregido y validación confirmada."
          : "Extracción marcada como errónea; validación confirmada.",
      );
      await ctx.recargar();
    } catch (err) {
      mensaje.className = "error";
      mensaje.textContent = err.message;
    }
  }

  for (const boton of caja.querySelectorAll("[data-corregir]")) {
    boton.addEventListener("click", () => {
      const datos = ctx.datos.find((d) => String(d.id) === boton.dataset.corregir);
      resolver(boton.dataset.corregir, "corregir_registro", valoresExtraidos(datos ?? {}));
    });
  }
  for (const boton of caja.querySelectorAll("[data-erroneo]")) {
    boton.addEventListener("click", () =>
      resolver(boton.dataset.erroneo, "marcar_extraido_erroneo"),
    );
  }
}
