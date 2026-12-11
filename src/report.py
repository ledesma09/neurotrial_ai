"""Generación del reporte resumido en Markdown.
"""

import json
import logging
from pathlib import Path

import pandas as pd

from src import config
from src.scoring import CRITERIA_COLUMNS

logger = logging.getLogger(__name__)

# Nombres legibles para cada columna de criterio.
CRITERIA_LABELS = {
    "is_randomized": "Aleatorización",
    "is_blinded": "Cegamiento",
    "has_control_group": "Grupo control",
    "has_adequate_sample_size": f"Tamaño muestral >= {config.MIN_SAMPLE_SIZE}",
    "has_defined_primary_outcome": "Desenlace primario definido",
    "has_posted_results": "Resultados publicados en el registro",
}

QUALITY_ORDER = ["ALTA", "MEDIA", "BAJA"]

LIMITATIONS = """\
- CONSORT es una guía para reportar **artículos publicados**; aquí se usan
  los campos del registro como aproximación (por ejemplo, la publicación de
  resultados). No equivale a una evaluación CONSORT completa.
- El umbral de tamaño muestral es una decisión metodológica ajustable
  (`MIN_SAMPLE_SIZE` en `config.py`), no un estándar universal.
- Los estudios muy recientes suelen no tener resultados publicados todavía,
  lo que reduce su puntaje sin implicar mala calidad.
- La muestra (20 estudios) no es representativa de toda la investigación
  en epilepsia."""


def to_markdown_table(headers: list[str], rows: list[list]) -> str:
    """Construye una tabla Markdown a partir de encabezados y filas."""
    header_line = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join([header_line, separator, *body])


def load_download_date(raw_path: Path) -> str:
    """Lee la fecha de descarga guardada en los metadatos del JSON crudo."""
    payload = json.loads(raw_path.read_text(encoding="utf-8"))
    return payload["downloaded_at_utc"]


def build_criteria_table(df: pd.DataFrame) -> str:
    """Tabla con cuántos estudios cumplen cada criterio."""
    total = len(df)
    rows = []
    for column, label in CRITERIA_LABELS.items():
        met = int(df[column].sum())
        rows.append([label, f"{met}/{total}", f"{met / total:.0%}"])
    return to_markdown_table(["Criterio", "Cumplen", "Porcentaje"], rows)


def build_quality_table(df: pd.DataFrame) -> str:
    """Tabla con cuántos estudios hay en cada categoría de calidad."""
    counts = df["quality_category"].value_counts()
    # reindex garantiza que aparezcan las tres categorías, incluso con 0.
    counts = counts.reindex(QUALITY_ORDER, fill_value=0)
    rows = [[category, int(count)] for category, count in counts.items()]
    return to_markdown_table(["Categoría", "Estudios"], rows)


def build_report(df: pd.DataFrame, downloaded_at: str) -> str:
    sample = df["enrollment_count"]
    max_score = len(CRITERIA_COLUMNS)

    sections = [
        f"# Calidad metodológica de ensayos clínicos: {config.CONDITION}",
        "\n".join(
            [
                "- **Fuente:** ClinicalTrials.gov (API v2)",
                f"- **Fecha de descarga (UTC):** {downloaded_at}",
                f"- **Estudios analizados:** {len(df)}",
                f"- **Filtros:** estado {config.OVERALL_STATUS}, "
                f"intervencionales, los {config.NUM_STUDIES} más recientes",
            ]
        ),
        "## Cumplimiento por criterio",
        build_criteria_table(df),
        "## Tamaño muestral",
        f"Mediana: {sample.median():.0f} participantes "
        f"(mínimo {sample.min():.0f}, máximo {sample.max():.0f}).",
        "## Distribución de calidad",
        f"Puntaje promedio: {df['quality_score'].mean():.1f} de {max_score}.",
        build_quality_table(df),
        "## Limitaciones",
        LIMITATIONS,
    ]
    return "\n\n".join(sections) + "\n"


def save_report(text: str, output_path: Path) -> Path:
    """Guarda el reporte en disco."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8")
    logger.info("Reporte guardado en %s", output_path)
    return output_path