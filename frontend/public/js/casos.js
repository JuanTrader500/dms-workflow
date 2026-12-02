import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";

const ESTADOS = [
  "REGISTRADA",
  "DOC_INCOMPLETA",
  "PENDIENTE_DECISION_ADMIN",
  "EN_REVISION_INCONSISTENCIA",
  "VALIDADA",
  "TRANSCRITA",
  "COBRADA",
  "PAGADA",
  "RECHAZADA",
  "ARCHIVADA",
];
const TIPOS = [
  "ENFERMEDAD_GENERAL",
  "ACCIDENTE_LABORAL",
  "ACCIDENTE_TRANSITO",
  "LICENCIA_MATERNIDAD",
  "LICENCIA_PATERNIDAD",
];

const yo = await requerirSesion(null);
const contenido = document.getElementById("contenido");

function opciones(valores) {
  return valores.map((v) => `<option value="${v}">${v.replaceAll("_", " ")}</option>`).join("");
}

if (yo) {
  contenido.innerHTML = `
    <div class="filtros">
      <label>Estado<select id="filtro-estado"><option value="">Todos</option>${opciones(ESTADOS)}</select></label>
      <label>Tipo<select id="filtro-tipo"><option value="">Todos</option>${opciones(TIPOS)}</select></label>
      <label>Entidad<select id="filtro-entidad"><option value="">Todas</option></select></label>
      <button class="secundario" id="limpiar">Limpiar</button>
      <span class="espacio"></span>
      <a href="caso_nuevo.html"><button type="button">Registrar caso</button></a>
    </div>
    <p id="conteo" class="pista"></p>
    <div id="tabla"></div>`;

  const tabla = document.getElementById("tabla");
  const conteo = document.getElementById("conteo");

  function consulta() {
    const parametros = new URLSearchParams();
    for (const [id, campo] of [
      ["filtro-estado", "estado"],
      ["filtro-tipo", "tipo_caso"],
      ["filtro-entidad", "entidad"],
    ]) {
      const valor = document.getElementById(id).value;
      if (valor) parametros.set(campo, valor);
    }
    const texto = parametros.toString();
    return texto ? `?${texto}` : "";
  }

  async function cargar() {
    tabla.innerHTML = '<p class="pista">Cargando…</p>';
    try {
      const datos = await api(`/incapacidades/${consulta()}`);
      const casos = datos.results ?? datos;
      conteo.textContent = `${datos.count ?? casos.length} caso(s)`;
      if (!casos.length) {
        tabla.innerHTML = '<p class="banner">No hay casos con esos filtros.</p>';
        return;
      }
      tabla.innerHTML = `
        <table>
          <thead><tr><th>Caso</th><th>Colaborador</th><th>Tipo</th><th>Inicio</th><th>Estado</th><th>Límite transcripción</th></tr></thead>
          <tbody>
            ${casos
              .map(
                (c) => `<tr>
                  <td><a href="caso_detalle.html?id=${c.id}">#${c.id}</a></td>
                  <td>${c.colaborador_nombre ?? ""}</td>
                  <td>${String(c.tipo_caso).replaceAll("_", " ")}</td>
                  <td>${c.fecha_inicio ?? ""}</td>
                  <td><span class="etiqueta estado-${c.estado}">${String(c.estado).replaceAll("_", " ")}</span></td>
                  <td>${c.fecha_limite_transcripcion ?? "—"}</td>
                </tr>`,
              )
              .join("")}
          </tbody>
        </table>`;
    } catch (err) {
      tabla.innerHTML = `<p class="banner error">${err.message}</p>`;
    }
  }

  try {
    const entidades = await api("/entidades/");
    const lista = entidades.results ?? entidades;
    document.getElementById("filtro-entidad").innerHTML += lista
      .map((e) => `<option value="${e.id}">${e.nombre}</option>`)
      .join("");
  } catch {
    // Si el rol no puede listar entidades, se omite el filtro; no bloquea la pantalla.
  }

  for (const id of ["filtro-estado", "filtro-tipo", "filtro-entidad"]) {
    document.getElementById(id).addEventListener("change", cargar);
  }
  document.getElementById("limpiar").addEventListener("click", () => {
    for (const id of ["filtro-estado", "filtro-tipo", "filtro-entidad"]) {
      document.getElementById(id).value = "";
    }
    cargar();
  });

  await cargar();
}
