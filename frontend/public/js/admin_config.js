import { requerirSesion } from "./guard.js";
import "./layout.js";

const yo = await requerirSesion(["AUXILIAR_ADMIN_PERSONAL"]);
const contenido = document.getElementById("contenido");
if (yo && contenido) {
  contenido.innerHTML = '<p class="banner">Configuración: pantalla reservada para una fase posterior del plan.</p>';
}
