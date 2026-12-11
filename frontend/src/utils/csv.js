/**
 * Utilidades para exportar datos a CSV desde el navegador.
 * No dependen de React: son funciones puras, fáciles de probar y reutilizar.
 */

// Marca de orden de bytes: hace que Excel interprete el archivo como UTF-8
// y muestre bien los acentos.
const UTF8_BOM = "\uFEFF";

/**
 * Convierte un valor en texto seguro para una celda CSV (formato RFC 4180):
 * si contiene comas, comillas o saltos de línea, se envuelve en comillas y
 * las comillas internas se duplican.
 *
 * @param {unknown} value
 * @returns {string}
 */
function escapeCsvValue(value) {
  if (value === null || value === undefined) return "";

  let text = String(value);

  // Protección contra "inyección de fórmulas": un texto que empieza con
  // = + - @ podría ejecutarse como fórmula al abrirlo en Excel.
  if (typeof value === "string" && /^[=+\-@]/.test(text)) {
    text = `'${text}`;
  }

  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

/**
 * Convierte una lista de objetos en texto CSV. Las columnas salen de las
 * claves del primer objeto, en su orden original.
 *
 * @param {Record<string, unknown>[]} rows
 * @returns {string}
 */
export function toCsv(rows) {
  if (rows.length === 0) return "";

  const headers = Object.keys(rows[0]);
  const lines = [
    headers.join(","),
    ...rows.map((row) =>
      headers.map((header) => escapeCsvValue(row[header])).join(","),
    ),
  ];
  return lines.join("\r\n");
}

/**
 * Genera un nombre de archivo como "matriz_calidad_epilepsy_2026-11-30.csv".
 *
 * @param {string} condition - Condición buscada.
 * @returns {string}
 */
export function buildCsvFilename(condition) {
  const slug = condition.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-");
  const today = new Date().toISOString().slice(0, 10);
  return `matriz_calidad_${slug}_${today}.csv`;
}

/**
 * Dispara la descarga de un archivo de texto en el navegador.
 *
 * @param {string} filename
 * @param {string} content
 */
export function downloadTextFile(filename, content) {
  const blob = new Blob([UTF8_BOM + content], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);

  // Truco estándar: un enlace invisible con el atributo "download" al que
  // se le hace clic por código.
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();

  URL.revokeObjectURL(url); // libera la memoria del archivo temporal
}