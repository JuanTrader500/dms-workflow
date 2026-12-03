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
    '<a class="marca" href="dashboard.html" aria-label="DMS Workflow, ir al resumen">',
    '<span class="marca-simbolo" aria-hidden="true">',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">',
    '<path d="M3 12h3.6l2.1-5.8 4.2 11.6 2.2-5.8H21"/>',
    "</svg>",
    "</span>",
    '<span class="marca-texto"><strong>DMS Workflow</strong><small>Gestión de incapacidades</small></span>',
    "</a>",
    '<nav class="nav-enlaces" aria-label="Navegación principal">',
    ...ENLACES.map(
      ([href, texto, clave]) =>
        `<a href="${href}"${clave === activo ? ' class="activo" aria-current="page"' : ""}>${texto}</a>`,
    ),
    "</nav>",
    '<span class="espacio"></span>',
    "<span data-usuario></span>",
    '<button class="secundario" id="salir">Salir</button>',
  ].join("");
  document.getElementById("salir").addEventListener("click", logout);
}

// Auto-montaje: cada página declara <body data-pagina="...">.
montarNavegacion(document.body?.dataset?.pagina || null);
