// Cliente HTTP mínimo. Access token en memoria; refresh en sessionStorage (se borra al cerrar la pestaña).
import { limpiarCodigos } from "./texto.js";

const API = "/api/v1";
const TIEMPO_MAXIMO_MS = 60000;
let accessToken = null;

function fetchConTiempo(url, opciones = {}) {
  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), TIEMPO_MAXIMO_MS);
  return fetch(url, { ...opciones, signal: controlador.signal }).finally(() =>
    clearTimeout(temporizador),
  );
}

function errorDeRed(error) {
  if (error?.name === "AbortError") {
    return new Error("La solicitud tardó demasiado. Recarga la página e intenta de nuevo.");
  }
  return error;
}

export function haySesion() { return !!(accessToken || sessionStorage.getItem("refresh")); }

async function refrescar() {
  const refresh = sessionStorage.getItem("refresh");
  if (!refresh) return false;
  let r;
  try {
    r = await fetchConTiempo(`${API}/auth/refresh/`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ refresh }) });
  } catch {
    return false;
  }
  if (!r.ok) return false;
  accessToken = (await r.json()).access;
  return true;
}

export async function login(username, password) {
  let r;
  try {
    r = await fetchConTiempo(`${API}/auth/login/`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username, password }) });
  } catch (error) {
    throw errorDeRed(error);
  }
  if (!r.ok) throw new Error("Credenciales inválidas");
  const d = await r.json();
  accessToken = d.access;
  sessionStorage.setItem("refresh", d.refresh);
}

export function logout() { accessToken = null; sessionStorage.removeItem("refresh"); location.href = "index.html"; }

export async function api(ruta, { method = "GET", body, form } = {}) {
  if (!accessToken && !(await refrescar())) { location.href = "index.html"; return; }
  const headers = { Authorization: `Bearer ${accessToken}` };
  let payload;
  if (form) { payload = form; } else if (body) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }
  let r;
  try {
    r = await fetchConTiempo(`${API}${ruta}`, { method, headers, body: payload });
  } catch (error) {
    throw errorDeRed(error);
  }
  if (r.status === 401 && (await refrescar())) {
    headers.Authorization = `Bearer ${accessToken}`;
    try {
      r = await fetchConTiempo(`${API}${ruta}`, { method, headers, body: payload });
    } catch (error) {
      throw errorDeRed(error);
    }
  }
  const datos = r.status === 204 ? null : await r.json().catch(() => null);
  if (!r.ok) {
    const detalle = limpiarCodigos(datos?.detalle || "Error en la solicitud");
    if (datos && typeof datos === "object" && "detalle" in datos) datos.detalle = detalle;
    const e = new Error(detalle);
    e.estado = r.status;
    e.datos = datos;
    throw e;
  }
  return datos;
}

export async function apiBlob(ruta) {
  if (!accessToken && !(await refrescar())) { location.href = "index.html"; throw new Error("Sesión expirada."); }
  let r;
  try {
    r = await fetchConTiempo(`${API}${ruta}`, { headers: { Authorization: `Bearer ${accessToken}` } });
  } catch (error) {
    throw errorDeRed(error);
  }
  if (r.status === 401 && (await refrescar())) {
    try {
      r = await fetchConTiempo(`${API}${ruta}`, { headers: { Authorization: `Bearer ${accessToken}` } });
    } catch (error) {
      throw errorDeRed(error);
    }
  }
  if (!r.ok) { const e = new Error("No fue posible abrir la evidencia."); e.estado = r.status; throw e; }
  return r.blob();
}
