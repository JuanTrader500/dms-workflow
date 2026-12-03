// Utilidades compartidas de la pantalla de detalle (Fase 2).
import { limpiarCodigos } from "../texto.js";

export function esc(valor) {
  return limpiarCodigos(valor).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
}

export function lista(datos) {
  if (Array.isArray(datos)) return datos;
  return datos?.results ?? [];
}

export function hoyISO() {
  return new Date().toISOString().slice(0, 10);
}

export function legible(valor) {
  return String(valor ?? "").replaceAll("_", " ");
}

export function puedeEscribir(usuario, roles = ["AUXILIAR_ADMIN_PERSONAL"]) {
  return !!usuario && roles.includes(usuario.rol);
}

export function dinero(valor) {
  if (valor === null || valor === undefined || valor === "") return "—";
  return Number(valor).toLocaleString("es-CO", { minimumFractionDigits: 2 });
}
