import { QUALITY_CATEGORIES, QUALITY_LABELS } from "../constants";

/**
 * Barra segmentada con la proporción de estudios en cada categoría.
 * La leyenda con números evita depender solo del color para entenderla.
 */
function QualityDistribution({ summary }) {
  return (
    <section>
      <h2>Distribución de calidad</h2>
      <div className="segmented">
        {QUALITY_CATEGORIES.map((category) => {
          const count = summary.quality_counts[category];
          if (count === 0) return null; // no dibujamos segmentos vacíos
          const percent = (count / summary.total) * 100;
          return (
            <div
              key={category}
              className={`segment segment-${category.toLowerCase()}`}
              style={{ width: `${percent}%` }}
              title={`${QUALITY_LABELS[category]}: ${count}`}
            />
          );
        })}
      </div>
      <ul className="legend">
        {QUALITY_CATEGORIES.map((category) => (
          <li key={category}>
            <span className={`dot dot-${category.toLowerCase()}`} />
            {QUALITY_LABELS[category]}: {summary.quality_counts[category]}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default QualityDistribution;