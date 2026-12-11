"""Cálculo de la matriz de calidad metodológica.

Cada criterio se guarda en su propia columna (1 = cumple, 0 = no cumple)
para que el resultado sea auditable. El puntaje total es la suma de los
criterios. Un dato faltante se considera "no cumple": lo no reportado no
puede darse por cumplido.
"""

import logging

import pandas as pd

from src import config

logger = logging.getLogger(__name__)

CRITERIA_COLUMNS = [
    "is_randomized",
    "is_blinded",
    "has_control_group",
    "has_adequate_sample_size",
    "has_defined_primary_outcome",
    "has_posted_results",
]


def classify_quality(score: int) -> str:
    """Traduce el puntaje numérico a una categoría (ALTA, MEDIA o BAJA)."""
    if score >= config.HIGH_QUALITY_MIN_SCORE:
        return "ALTA"
    if score >= config.MEDIUM_QUALITY_MIN_SCORE:
        return "MEDIA"
    return "BAJA"


def add_quality_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una copia de la tabla con criterios, puntaje y categoría."""
    result = df.copy()  # no modificamos la tabla original

    # Los brazos vacíos (NaN) se tratan como texto vacío para poder buscar en ellos.
    arm_types = result["arm_types"].fillna("")
    control_pattern = "|".join(config.CONTROL_ARM_TYPES)

    result["is_randomized"] = result["allocation"].eq("RANDOMIZED")
    result["is_blinded"] = result["masking"].isin(config.BLINDED_MASKING_LEVELS)
    result["has_control_group"] = arm_types.str.contains(control_pattern)
    # .ge() con un valor NaN devuelve False, justo lo que queremos.
    result["has_adequate_sample_size"] = result["enrollment_count"].ge(
        config.MIN_SAMPLE_SIZE
    )
    result["has_defined_primary_outcome"] = (
        result["primary_outcome"].notna()
        & result["primary_outcome_timeframe"].notna()
    )
    result["has_posted_results"] = result["has_results"].astype(bool)

    # True/False -> 1/0 para poder sumar y leer mejor en Excel.
    result[CRITERIA_COLUMNS] = result[CRITERIA_COLUMNS].astype(int)
    result["quality_score"] = result[CRITERIA_COLUMNS].sum(axis=1)
    result["quality_category"] = result["quality_score"].apply(classify_quality)

    logger.info("Matriz de calidad calculada para %d estudios.", len(result))
    return result