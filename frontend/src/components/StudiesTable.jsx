import { useMemo, useState } from "react";
import { QUALITY_CATEGORIES, QUALITY_LABELS, getCriteriaLabels } from "../constants";

const CT_GOV_STUDY_URL = "https://clinicaltrials.gov/study/";

/**
 * Compara dos valores para ordenar. Los valores vacíos (null) siempre
 * quedan al final, sin importar la dirección del orden.
 */
function compareValues(a, b, direction) {
  if (a == null && b == null) return 0;
  if (a == null) return 1;
  if (b == null) return -1;
  const result = typeof a === "string" ? a.localeCompare(b) : a - b;
  return direction === "asc" ? result : -result;
}

/**
 * Tabla de estudios con filtro de texto, filtro por categoría y orden.
 *
 * @param {{studies: object[], minSampleSize: number}} props
 */
function StudiesTable({ studies, minSampleSize }) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("ALL");
  const [sort, setSort] = useState({ key: "quality_score", direction: "desc" });

  const criteriaLabels = getCriteriaLabels(minSampleSize);

  // Lista derivada: se recalcula solo cuando cambian sus dependencias.
  // No se guarda en useState porque se puede calcular a partir del resto.
  const visibleStudies = useMemo(() => {
    const text = query.trim().toLowerCase();
    return studies
      .filter((study) => category === "ALL" || study.quality_category === category)
      .filter(
        (study) =>
          !text ||
          study.title?.toLowerCase().includes(text) ||
          study.nct_id?.toLowerCase().includes(text),
      )
      // filter() crea un arreglo nuevo, así que sort() no altera "studies".
      .sort((a, b) => compareValues(a[sort.key], b[sort.key], sort.direction));
  }, [studies, query, category, sort]);

  const toggleSort = (key) => {
    setSort((current) =>
      current.key === key
        ? { key, direction: current.direction === "asc" ? "desc" : "asc" }
        : { key, direction: key === "title" ? "asc" : "desc" },
    );
  };

  const ariaSort = (key) =>
    sort.key !== key ? "none" : sort.direction === "asc" ? "ascending" : "descending";

  const sortableHeader = (key, label) => (
    <th aria-sort={ariaSort(key)}>
      <button type="button" className="sort-button" onClick={() => toggleSort(key)}>
        {label}
        {sort.key === key && (sort.direction === "asc" ? " ▲" : " ▼")}
      </button>
    </th>
  );

  return (
    <section>
      <h2>Estudios</h2>

      <div className="table-controls">
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Filtrar por título o NCT…"
          aria-label="Filtrar estudios por título o identificador NCT"
        />
        <select
          value={category}
          onChange={(event) => setCategory(event.target.value)}
          aria-label="Filtrar por categoría de calidad"
        >
          <option value="ALL">Todas las categorías</option>
          {QUALITY_CATEGORIES.map((item) => (
            <option key={item} value={item}>
              Calidad {QUALITY_LABELS[item].toLowerCase()}
            </option>
          ))}
        </select>
        <span>
          {visibleStudies.length} de {studies.length} estudios
        </span>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              {sortableHeader("title", "Estudio")}
              {sortableHeader("enrollment_count", "Participantes")}
              {Object.entries(criteriaLabels).map(([key, label]) => (
                <th key={key}>{label}</th>
              ))}
              {sortableHeader("quality_score", "Puntaje")}
              <th>Calidad</th>
            </tr>
          </thead>
          <tbody>
            {visibleStudies.map((study) => (
              <tr key={study.nct_id}>
                <td>
                  <a href={`${CT_GOV_STUDY_URL}${study.nct_id}`} target="_blank" rel="noreferrer">
                    {study.nct_id}
                  </a>
                  <div>{study.title}</div>
                </td>
                <td>{study.enrollment_count ?? "—"}</td>
                {Object.entries(criteriaLabels).map(([key, label]) => (
                  <td key={key} aria-label={`${label}: ${study[key] === 1 ? "sí" : "no"}`}>
                    {study[key] === 1 ? "✓" : "✗"}
                  </td>
                ))}
                <td>{study.quality_score}</td>
                <td>
                  <span className={`badge badge-${study.quality_category.toLowerCase()}`}>
                    {QUALITY_LABELS[study.quality_category]}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {visibleStudies.length === 0 && <p>Ningún estudio coincide con el filtro.</p>}
      </div>
    </section>
  );
}

export default StudiesTable;