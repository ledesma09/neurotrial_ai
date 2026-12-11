/**
 * Cliente de la API del backend (FastAPI).
 *
 * Aquí vive TODA la comunicación HTTP. Los componentes no llaman a fetch
 * directamente: así, si la dirección o el formato cambian, se corrige
 * en un solo lugar.
 */

// Dirección del backend. Se puede sobrescribir con la variable de entorno
// VITE_API_URL; si no existe, se usa la dirección local por defecto.
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

/**
 * Pide al backend el análisis de calidad de una condición médica.
 *
 * @param {string} condition - Condición a buscar (ej. "epilepsy").
 * @param {{limit?: number, signal?: AbortSignal}} options
 * @returns {Promise<{condition: string, summary: object, studies: object[]}>}
 * @throws {Error} Con un mensaje legible si el servidor responde con error.
 */
export async function fetchAnalysis(condition, { limit = 20, signal } = {}) {
  const params = new URLSearchParams({ condition, limit: String(limit) });
  const response = await fetch(`${API_URL}/api/analysis?${params}`, { signal });

  if (!response.ok) {
    // FastAPI responde {"detail": "..."}; si no se puede leer, usamos {}.
    const body = await response.json().catch(() => ({}));
    // En errores de validación (422) "detail" es una lista, no un texto.
    const detail = typeof body.detail === "string" ? body.detail : null;
    throw new Error(detail ?? "La búsqueda no es válida o el servidor falló.");
  }

  return response.json();
}