"""Punto de entrada: ejecuta el pipeline paso a paso."""

import logging

from src import config
from src.download import fetch_studies, save_raw_studies
from src.extract import (
    load_raw_studies,
    save_dataframe,
    studies_to_dataframe,
    warn_on_empty_columns,
)
from src.report import build_report, load_download_date, save_report
from src.scoring import add_quality_scores


"""Descarga los datos solo si aún no existen.

    Reutilizar el JSON ya descargado evita que los datos cambien entre
    ejecuciones (los registros se actualizan con el tiempo) y mantiene el
    análisis reproducible.
"""

def ensure_raw_data() -> None:
    if config.RAW_STUDIES_FILE.exists():
        logging.info("Se reutilizan los datos crudos existentes.")
        return
    save_raw_studies(fetch_studies(), config.RAW_STUDIES_FILE)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    ensure_raw_data()
    studies = load_raw_studies(config.RAW_STUDIES_FILE)
    table = studies_to_dataframe(studies)
    warn_on_empty_columns(table)
    save_dataframe(table, config.EXTRACTED_CSV_FILE)

    quality_matrix = add_quality_scores(table)
    save_dataframe(quality_matrix, config.QUALITY_MATRIX_CSV_FILE)

    downloaded_at = load_download_date(config.RAW_STUDIES_FILE)
    report_text = build_report(quality_matrix, downloaded_at)
    save_report(report_text, config.REPORT_FILE)


if __name__ == "__main__":
    main()