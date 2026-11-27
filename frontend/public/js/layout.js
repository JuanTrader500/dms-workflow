// Navegación común inyectada en todas las pantallas (Fase 0).
// Evita duplicar el <header> en cada HTML y centraliza el enlace de salida.
import { logout } from "./api.js";

const ENLACES = [
  ["dashboard.html", "Resumen", "resumen"],
  ["casos.html", "Casos", "casos"],
  ["caso_nuevo.html", "Registrar caso", "caso_nuevo"],
  ["alertas.html", "Alertas", "alertas"],
  ["cobro.html", "Cobro", "cobro"],
  ["conciliacion.html", "Conciliación", "conciliacion"],
  ["reportes.html", "Reportes", "reportes"],
  ["admin_config.html", "Configuración", "configuracion"],
];

export function montarNavegacion(activo = null) {
  const header = document.querySelector("header.nav");
  if (!header) return;
  header.innerHTML = [
    "<strong>DMS Workflow</strong>",
    ...ENLACES.map(
      ([href, texto, clave]) =>
        `<a href="${href}"${clave === activo ? ' class="activo"' : ""}>${texto}</a>`,
    ),
    '<span class="espacio"></span>',
    "<span data-usuario></span>",
    '<button class="secundario" id="salir">Salir</button>',
  ].join("");
  document.getElementById("salir").addEventListener("click", logout);
}

// Auto-montaje: cada página declara <body data-pagina="...">.
montarNavegacion(document.body?.dataset?.pagina || null);
