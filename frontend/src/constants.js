/**
 * Constantes compartidas por varios componentes.
 * Las claves de los criterios deben coincidir con las columnas que
 * devuelve el backend (CRITERIA_COLUMNS en scoring.py).
 */

export const QUALITY_CATEGORIES = ["ALTA", "MEDIA", "BAJA"];

export const QUALITY_LABELS = { ALTA: "Alta", MEDIA: "Media", BAJA: "Baja" };

/**
 * Nombres legibles de cada criterio. Es una función porque el umbral de
 * tamaño muestral lo define el backend (MIN_SAMPLE_SIZE) y no queremos
 * escribirlo a mano en dos lugares.
 */
export function getCriteriaLabels(minSampleSize) {
  return {
    is_randomized: "Aleatorización",
    is_blinded: "Cegamiento",
    has_control_group: "Grupo control",
    has_adequate_sample_size: `Tamaño muestral ≥ ${minSampleSize}`,
    has_defined_primary_outcome: "Desenlace primario definido",
    has_posted_results: "Resultados publicados",
  };
}