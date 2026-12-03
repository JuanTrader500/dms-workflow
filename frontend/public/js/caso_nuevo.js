import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL"]);
const contenido = document.getElementById("contenido");

const TIPOS = [
  ["ENFERMEDAD_GENERAL", "Enfermedad general"],
  ["ACCIDENTE_LABORAL", "Accidente laboral"],
  ["ACCIDENTE_TRANSITO", "Accidente de tránsito"],
  ["LICENCIA_MATERNIDAD", "Licencia de maternidad"],
  ["LICENCIA_PATERNIDAD", "Licencia de paternidad"],
];
const CANALES = [
  ["RECEPCION_FISICA", "Recepción física"],
  ["OFICINAS_PRINCIPALES", "Oficinas principales"],
  ["LIDERES_COMERCIALES", "Líderes comerciales"],
  ["CORREO_ELECTRONICO", "Correo electrónico"],
];

const estado = { paso: 1, colaborador: null, datos: null };

function opciones(pares) {
  return pares.map(([valor, texto]) => `<option value="${valor}">${texto}</option>`).join("");
}

function hoyISO() {
  return new Date().toISOString().slice(0, 10);
}

function pasos() {
  return `
    <div class="pasos" id="pasos"></div>
    <div id="paso-contenido"></div>
    <p id="error-formulario" class="error" role="alert"></p>
    <div class="acciones">
      <button type="button" class="secundario" id="anterior">Anterior</button>
      <button type="button" id="siguiente">Siguiente</button>
    </div>`;
}

function renderChips() {
  const etapas = ["Colaborador", "Datos del caso", "Confirmación"];
  document.getElementById("pasos").innerHTML = etapas
    .map((titulo, indice) => {
      const numero = indice + 1;
      const clase =
        numero < estado.paso ? " completado" : numero === estado.paso ? " activo" : "";
      return `
        <div class="paso${clase}"${numero === estado.paso ? ' aria-current="step"' : ""}>
          <span class="paso-numero">${numero < estado.paso ? "✓" : numero}</span>
          <span class="paso-texto">
            <small>Paso ${numero} de 3</small>
            <strong>${titulo}</strong>
          </span>
        </div>`;
    })
    .join("");
}

function renderPaso() {
  renderChips();
  const caja = document.getElementById("paso-contenido");
  if (estado.paso === 1) {
    caja.innerHTML = `
      <div class="card">
        <label>Identificación o nombre del colaborador
          <input id="busqueda" placeholder="Ej. 1000000001" autocomplete="off">
        </label>
        <button type="button" class="secundario" id="buscar">Buscar</button>
        <div id="resultados"></div>
        <p class="pista">Solo se muestran colaboradores activos.</p>
      </div>`;
    document.getElementById("buscar").addEventListener("click", buscar);
    document.getElementById("busqueda").addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        buscar();
      }
    });
    if (estado.colaborador) {
      document.getElementById("resultados").innerHTML = seleccionado(estado.colaborador);
    }
  } else if (estado.paso === 2) {
    caja.innerHTML = `
      <div class="card grid-2">
        <label>Tipo de caso<select id="tipo_caso">${opciones(TIPOS)}</select></label>
        <label>Canal de recepción<select id="canal">${opciones(CANALES)}</select></label>
        <label>Fecha de inicio<input id="fecha_inicio" type="date" required></label>
        <label>Fecha de fin (opcional)<input id="fecha_fin" type="date"></label>
        <label>Fecha de expedición (opcional)<input id="fecha_expedicion" type="date"></label>
      </div>`;
  } else {
    const campos = estado.datos ?? {};
    caja.innerHTML = `
      <div class="card">
        <p><strong>Colaborador:</strong> ${estado.colaborador?.nombre} (${estado.colaborador?.identificacion})</p>
        <p><strong>Tipo:</strong> ${campos.tipo_caso}</p>
        <p><strong>Canal:</strong> ${campos.canal}</p>
        <p><strong>Inicio:</strong> ${campos.fecha_inicio} · <strong>Fin:</strong> ${campos.fecha_fin || "—"}</p>
        <label>Fecha de remisión a la empresa
          <input id="fecha_remision" type="date" value="${hoyISO()}">
        </label>
        <p class="pista">Una remisión tardía se marca para seguimiento, pero no bloquea el registro.</p>
      </div>`;
  }
  document.getElementById("anterior").disabled = estado.paso === 1;
  document.getElementById("siguiente").textContent = estado.paso === 3 ? "Registrar caso" : "Siguiente";
}

function seleccionado(colaborador) {
  return `<p class="exito">Seleccionado: <strong>${colaborador.nombre}</strong> (${colaborador.identificacion})</p>`;
}

async function buscar() {
  const q = document.getElementById("busqueda").value.trim();
  const resultados = document.getElementById("resultados");
  if (!q) return;
  resultados.innerHTML = '<p class="pista">Buscando…</p>';
  try {
    const datos = await api(`/colaboradores/?q=${encodeURIComponent(q)}`);
    const lista = datos.results ?? datos;
    if (!lista.length) {
      resultados.innerHTML = '<p class="banner">No se encontraron colaboradores activos.</p>';
      return;
    }
    resultados.innerHTML = `
      <table>
        <thead><tr><th>Identificación</th><th>Nombre</th><th></th></tr></thead>
        <tbody>
          ${lista
            .map(
              (c) =>
                `<tr><td>${c.identificacion}</td><td>${c.nombre}</td><td><button type="button" class="secundario" data-elegir="${c.id}">Elegir</button></td></tr>`,
            )
            .join("")}
        </tbody>
      </table>`;
    for (const boton of resultados.querySelectorAll("[data-elegir]")) {
      boton.addEventListener("click", () => {
        estado.colaborador = lista.find((c) => String(c.id) === boton.dataset.elegir);
        resultados.innerHTML = seleccionado(estado.colaborador);
      });
    }
  } catch (err) {
    resultados.innerHTML = `<p class="banner error">${err.message}</p>`;
  }
}

function leerPaso2(validar = true) {
  const valor = (id) => document.getElementById(id)?.value ?? "";
  const datos = {
    tipo_caso: valor("tipo_caso"),
    canal: valor("canal"),
    fecha_inicio: valor("fecha_inicio"),
    fecha_fin: valor("fecha_fin") || null,
    fecha_expedicion: valor("fecha_expedicion") || null,
  };
  if (validar && !datos.fecha_inicio) throw new Error("La fecha de inicio es obligatoria.");
  return datos;
}

async function registrar() {
  const datos = {
    colaborador_id: estado.colaborador.id,
    ...estado.datos,
    fecha_remision: document.getElementById("fecha_remision").value || null,
  };
  const boton = document.getElementById("siguiente");
  boton.disabled = true;
  try {
    const creado = await api("/incapacidades/", { method: "POST", body: datos });
    location.href = `caso_detalle.html?id=${creado.id}`;
  } catch (err) {
    document.getElementById("error-formulario").textContent = err.message;
    boton.disabled = false;
  }
}

if (yo) {
  contenido.innerHTML = `<form id="form-caso" class="card">${pasos()}</form>`;
  renderPaso();

  document.getElementById("anterior").addEventListener("click", () => {
    if (estado.paso > 1) {
      estado.paso -= 1;
      renderPaso();
    }
  });

  document.getElementById("siguiente").addEventListener("click", async () => {
    const error = document.getElementById("error-formulario");
    error.textContent = "";
    try {
      if (estado.paso === 1) {
        if (!estado.colaborador) throw new Error("Seleccione un colaborador.");
      } else if (estado.paso === 2) {
        estado.datos = leerPaso2(true);
      }
      if (estado.paso < 3) {
        estado.paso += 1;
        renderPaso();
        return;
      }
      await registrar();
    } catch (err) {
      error.textContent = err.message;
    }
  });
}
