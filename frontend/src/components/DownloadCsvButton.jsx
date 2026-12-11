import { buildCsvFilename, downloadTextFile, toCsv } from "../utils/csv";

/**
 * Botón que descarga la matriz de calidad completa como archivo CSV.
 *
 * @param {{studies: object[], condition: string}} props
 */
function DownloadCsvButton({ studies, condition }) {
  const handleClick = () => {
    downloadTextFile(buildCsvFilename(condition), toCsv(studies));
  };

  return (
    <button type="button" className="button-secondary" onClick={handleClick}>
      Descargar CSV ({studies.length} estudios)
    </button>
  );
}

export default DownloadCsvButton;