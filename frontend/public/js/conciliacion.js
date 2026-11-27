import { requerirSesion } from "./guard.js";
import "./layout.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL", "CONTABILIDAD"]);
const contenido = document.getElementById("contenido");
if (yo && contenido) {
  contenido.innerHTML = '<p class="banner">Conciliación contable: pantalla reservada para una fase posterior del plan.</p>';
}
