// Limpieza de referencias internas de requisitos en textos visibles para el usuario.
const REFERENCIA_ENTRE_PARENTESIS =
  /\s*\((?:RF|RNF|RN)-[^)]*\)|\s*\((?:decisi[oó]n)\s+\d+\)/gi;
const CODIGO_SUELTO = /\s*\b(?:RF|RNF|RN)-\d+(?:\/\d+)*\b/gi;

export function limpiarCodigos(valor) {
  return String(valor ?? "")
    .replace(REFERENCIA_ENTRE_PARENTESIS, "")
    .replace(CODIGO_SUELTO, "")
    .replace(/[ \t]{2,}/g, " ");
}
