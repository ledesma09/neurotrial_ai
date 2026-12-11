/**
 * Tarjetas con los indicadores globales del análisis.
 *
 * @param {{summary: object}} props - El objeto "summary" que devuelve la API.
 */
function SummaryCards({ summary }) {
  const highQualityPercent = summary.total
    ? Math.round((summary.quality_counts.ALTA / summary.total) * 100)
    : 0;

  const cards = [
    { label: "Estudios analizados", value: summary.total },
    { label: "Puntaje promedio", value: `${summary.mean_score} / ${summary.max_score}` },
    {
      label: "Mediana de participantes",
      // null significa que ningún estudio reportó su tamaño muestral.
      value: summary.median_sample_size === null ? "—" : Math.round(summary.median_sample_size),
    },
    { label: "Calidad alta", value: `${highQualityPercent}%` },
  ];

  return (
    <ul className="cards" aria-label="Resumen del análisis">
      {cards.map((card) => (
        <li key={card.label} className="card">
          <span className="card-value">{card.value}</span>
          <span className="card-label">{card.label}</span>
        </li>
      ))}
    </ul>
  );
}

export default SummaryCards;