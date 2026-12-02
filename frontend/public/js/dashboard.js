import { api } from "./api.js";
import { requerirSesion } from "./guard.js";
import "./layout.js";

const yo = await requerirSesion(null);

function tarjeta(rotulo, numero) {
  return `<div class="tarjeta"><span class="numero">${numero}</span><span class="rotulo">${rotulo}</span></div>`;
}

if (yo) {
  const contenido = document.getElementById("contenido");
  try {
    const resumen = await api("/incapacidades/resumen/");
    const porEstado = resumen.por_estado ?? {};
    contenido.innerHTML = `
      <div class="tarjetas">
        ${tarjeta("Casos totales", resumen.total)}
        ${tarjeta("Registrados", porEstado.REGISTRADA ?? 0)}
        ${tarjeta("Documentación incompleta", porEstado.DOC_INCOMPLETA ?? 0)}
        ${tarjeta("En revisión por inconsistencia", resumen.en_revision)}
        ${tarjeta("Validados", porEstado.VALIDADA ?? 0)}
        ${tarjeta("Transcritos", porEstado.TRANSCRITA ?? 0)}
        ${tarjeta("Cobrados", porEstado.COBRADA ?? 0)}
        ${tarjeta("Pagados", porEstado.PAGADA ?? 0)}
        ${tarjeta("Rechazados", porEstado.RECHAZADA ?? 0)}
        ${tarjeta("Alertas abiertas", resumen.alertas_abiertas)}
      </div>
      <p class="pista">Los conteos se actualizan al recargar. Los casos en revisión requieren decisión humana (RF-008).</p>`;
  } catch (err) {
    contenido.innerHTML = `<p class="banner error">${err.message}</p>`;
  }
}
