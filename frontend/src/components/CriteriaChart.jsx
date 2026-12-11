import { getCriteriaLabels } from "../constants";

/**
 * Barras horizontales: qué porcentaje de estudios cumple cada criterio.
 */
function CriteriaChart({ summary }) {
  const labels = getCriteriaLabels(summary.min_sample_size);

  return (
    <section>
      <h2>Cumplimiento por criterio</h2>
      <ul className="bars">
        {Object.entries(labels).map(([key, label]) => {
          const met = summary.criteria[key];
          const percent = Math.round((met / summary.total) * 100);
          return (
            <li key={key}>
              <div className="bar-header">
                <span>{label}</span>
                <span>
                  {met}/{summary.total} · {percent}%
                </span>
              </div>
              <div className="bar-track">
                <div className="bar-fill" style={{ width: `${percent}%` }} />
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export default CriteriaChart;