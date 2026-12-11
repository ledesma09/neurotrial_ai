"""Extracción de campos metodológicos desde el JSON crudo de ClinicalTrials.gov.

Convierte cada estudio (un diccionario anidado) en un registro plano y
construye una tabla (DataFrame) con una fila por estudio.

Este módulo NO evalúa calidad: solo extrae. Los datos faltantes se
conservan como None/NaN en lugar de inventar valores, porque "no reportado"
es información válida para una auditoría.
"""

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

# Columna de salida -> ruta dentro de "protocolSection" para llegar al dato.
# Tener las rutas en un diccionario evita repetir código por cada campo
# y hace evidente de dónde sale cada columna (auditabilidad).
SIMPLE_FIELD_PATHS: dict[str, list[str]] = {
    "nct_id": ["identificationModule", "nctId"],
    "title": ["identificationModule", "briefTitle"],
    "overall_status": ["statusModule", "overallStatus"],
    "start_date": ["statusModule", "startDateStruct", "date"],
    "enrollment_count": ["designModule", "enrollmentInfo", "count"],
    "allocation": ["designModule", "designInfo", "allocation"],
    "intervention_model": ["designModule", "designInfo", "interventionModel"],
    "masking": ["designModule", "designInfo", "maskingInfo", "masking"],
}


def load_raw_studies(path: Path) -> list[dict]:
    """Lee el JSON crudo guardado por download.py y devuelve la lista de estudios."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["studies"]


def get_nested(data: dict, keys: list[str], default: Any = None) -> Any:
    """Navega un diccionario anidado siguiendo `keys` sin lanzar errores.

    Si algún nivel no existe, devuelve `default`. Es necesario porque la API
    omite los campos que el registrante no llenó.

    Ejemplo:
        get_nested({"a": {"b": 1}}, ["a", "b"])  -> 1
        get_nested({"a": {}}, ["a", "b"])        -> None
    """
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def extract_study_record(study: dict) -> dict:
    """Aplana un estudio en un diccionario con los campos de interés."""
    protocol = study.get("protocolSection", {})

    # 1) Campos simples: se recorren con el diccionario de rutas.
    record = {
        column: get_nested(protocol, path)
        for column, path in SIMPLE_FIELD_PATHS.items()
    }

    # 2) Campos que requieren manejar listas.
    arms = get_nested(protocol, ["armsInterventionsModule", "armGroups"], default=[])
    outcomes = get_nested(protocol, ["outcomesModule", "primaryOutcomes"], default=[])
    who_masked = get_nested(
        protocol, ["designModule", "designInfo", "maskingInfo", "whoMasked"], default=[]
    )
    first_outcome = outcomes[0] if outcomes else {}

    record["who_masked"] = "; ".join(who_masked)
    record["n_arms"] = len(arms)
    record["arm_types"] = "; ".join(arm.get("type", "UNKNOWN") for arm in arms)
    record["n_primary_outcomes"] = len(outcomes)
    record["primary_outcome"] = first_outcome.get("measure")
    record["primary_outcome_timeframe"] = first_outcome.get("timeFrame")

    # 3) Campo que vive fuera de protocolSection, al nivel del estudio.
    record["has_results"] = study.get("hasResults", False)

    return record


def studies_to_dataframe(studies: list[dict]) -> pd.DataFrame:
    """Construye la tabla con una fila por estudio."""
    records = [extract_study_record(study) for study in studies]
    logger.info("Se extrajeron %d registros.", len(records))
    return pd.DataFrame(records)

def warn_on_empty_columns(df: pd.DataFrame) -> None:
    """Avisa si alguna columna quedó totalmente vacía.

    Una columna 100% vacía casi siempre indica una ruta mal escrita en
    SIMPLE_FIELD_PATHS, no que los datos realmente no existan. Esta
    verificación convierte un error silencioso en una advertencia visible.
    """
    empty_columns = [col for col in df.columns if df[col].isna().all()]
    for column in empty_columns:
        logger.warning("La columna '%s' está completamente vacía. Revisa su ruta.", column)


def save_dataframe(df: pd.DataFrame, output_path: Path) -> Path:
    """Guarda la tabla como CSV.

    `utf-8-sig` agrega una marca que hace que Excel muestre bien los acentos.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    logger.info("CSV guardado en %s", output_path)
    return output_path