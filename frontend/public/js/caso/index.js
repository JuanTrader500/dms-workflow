// Orquestador del detalle del caso (Fase 2, F2-01..F2-04).
// Fase 0 solo deja el punto de entrada y los paneles separados por dueño.
import { requerirSesion } from "../guard.js";
import { montarNavegacion } from "../layout.js";
import { renderChecklist } from "./checklist.js";
import { renderCobro } from "./cobro.js";
import { renderDocumentos } from "./documentos.js";
import { renderIA } from "./ia.js";
import { renderRadicacion } from "./radicacion.js";

montarNavegacion("casos");
const yo = await requerirSesion(null);
const contenido = document.getElementById("contenido");

if (yo && contenido) {
  const paneles = ["checklist", "documentos", "ia", "radicacion", "cobro"];
  contenido.innerHTML = paneles
    .map((nombre) => `<section class="card" data-panel="${nombre}"></section>`)
    .join("");
  const panel = (nombre) => contenido.querySelector(`[data-panel="${nombre}"]`);
  renderChecklist(panel("checklist"), null);
  renderDocumentos(panel("documentos"), []);
  renderIA(panel("ia"), null);
  renderRadicacion(panel("radicacion"), []);
  renderCobro(panel("cobro"), null);
}
