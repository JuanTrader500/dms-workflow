import { requerirSesion } from "./guard.js";
import "./layout.js";

const yo = await requerirSesion(null);
const contenido = document.getElementById("contenido");
if (yo && contenido) {
  contenido.innerHTML = '<p class="banner">Alertas y notificaciones: pantalla reservada para una fase posterior del plan.</p>';
}
