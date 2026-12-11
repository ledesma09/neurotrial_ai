"""Resumen numérico de la matriz de calidad, listo para enviarse como JSON."""

import pandas as pd
from src import config
from src.report import QUALITY_ORDER
from src.scoring import CRITERIA_COLUMNS


"""Aqui hago el calculo de los indicadores globales de la matriz de calidad.
    Los valores los he convertido a tipos nativos de Python (int, float)
    porque los tipos de numpy no se pueden serializar a JSON.
    """

def build_summary(df: pd.DataFrame) -> dict:
    sample = df["enrollment_count"]
    quality_counts = (
        df["quality_category"].value_counts().reindex(QUALITY_ORDER, fill_value=0)
    )
    return {
        "total": len(df),
        "min_sample_size": config.MIN_SAMPLE_SIZE,
        "max_score": len(CRITERIA_COLUMNS),
        "mean_score": round(float(df["quality_score"].mean()), 2),
        # Si ningún estudio reporta tamaño, devolvemos None (null en JSON).
        "median_sample_size": None if sample.isna().all() else float(sample.median()),
        "criteria": {column: int(df[column].sum()) for column in CRITERIA_COLUMNS},
        "quality_counts": {name: int(n) for name, n in quality_counts.items()},
    }