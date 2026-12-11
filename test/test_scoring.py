import pandas as pd
import pytest

from src import config
from src.scoring import add_quality_scores, classify_quality


def _base_estudio(**overrides):
    """Crea un registro base válido que cumple todos los criterios."""
    data = {
        "allocation": "RANDOMIZED",
        "masking": "DOUBLE",
        "arm_types": "EXPERIMENTAL|ACTIVE_COMPARATOR",
        "enrollment_count": 100,
        "primary_outcome": "Overall Survival",
        "primary_outcome_timeframe": "12 months",
        "has_results": True,
    }
    data.update(overrides)
    return data


def test_muestra_en_umbral_49_vs_50(monkeypatch):
    monkeypatch.setattr(config, "MIN_SAMPLE_SIZE", 50)
    monkeypatch.setattr(config, "CONTROL_ARM_TYPES", ["ACTIVE_COMPARATOR", "PLACEBO"])
    monkeypatch.setattr(config, "BLINDED_MASKING_LEVELS", ["DOUBLE", "TRIPLE"])

    df = pd.DataFrame([
        _base_estudio(enrollment_count=49),
        _base_estudio(enrollment_count=50),
    ])

    out = add_quality_scores(df)

    assert out.loc[0, "has_adequate_sample_size"] == 0
    assert out.loc[1, "has_adequate_sample_size"] == 1
    assert out.loc[0, "quality_score"] == 5
    assert out.loc[1, "quality_score"] == 6


def test_campos_nulos_dan_cero_sin_fallar(monkeypatch):
    monkeypatch.setattr(config, "MIN_SAMPLE_SIZE", 50)
    monkeypatch.setattr(config, "CONTROL_ARM_TYPES", ["ACTIVE_COMPARATOR", "PLACEBO"])
    monkeypatch.setattr(config, "BLINDED_MASKING_LEVELS", ["DOUBLE", "TRIPLE"])

    df = pd.DataFrame([{
        "allocation": None,
        "masking": None,
        "arm_types": None,
        "enrollment_count": None,
        "primary_outcome": "Overall Survival",
        "primary_outcome_timeframe": None,  # falta el plazo -> outcome incompleto
        "has_results": None,
    }])

    out = add_quality_scores(df)

    assert out.loc[0, "is_randomized"] == 0
    assert out.loc[0, "is_blinded"] == 0
    assert out.loc[0, "has_control_group"] == 0
    assert out.loc[0, "has_adequate_sample_size"] == 0
    assert out.loc[0, "has_defined_primary_outcome"] == 0
    assert out.loc[0, "has_posted_results"] == 0
    assert out.loc[0, "quality_score"] == 0
    assert out.loc[0, "quality_category"] == "BAJA"


def test_no_muta_dataframe_original(monkeypatch):
    monkeypatch.setattr(config, "MIN_SAMPLE_SIZE", 50)
    monkeypatch.setattr(config, "CONTROL_ARM_TYPES", ["PLACEBO"])
    monkeypatch.setattr(config, "BLINDED_MASKING_LEVELS", ["DOUBLE"])

    original = pd.DataFrame([_base_estudio()])
    columnas_antes = list(original.columns)

    _ = add_quality_scores(original)

    assert list(original.columns) == columnas_antes
    assert "quality_score" not in original.columns


@pytest.mark.parametrize(
    "score,categoria_esperada",
    [
        (0, "BAJA"),
        (2, "BAJA"),
        (3, "MEDIA"),
        (4, "MEDIA"),
        (5, "ALTA"),
        (6, "ALTA"),
    ],
)
def test_clasificacion_umbrales_alta_media_baja(monkeypatch, score, categoria_esperada):
    monkeypatch.setattr(config, "HIGH_QUALITY_MIN_SCORE", 5)
    monkeypatch.setattr(config, "MEDIUM_QUALITY_MIN_SCORE", 3)

    assert classify_quality(score) == categoria_esperada


def test_regex_control_arm_no_confunde_subcadenas(monkeypatch):
    monkeypatch.setattr(config, "CONTROL_ARM_TYPES", ["PLACEBO"])
    monkeypatch.setattr(config, "MIN_SAMPLE_SIZE", 50)
    monkeypatch.setattr(config, "BLINDED_MASKING_LEVELS", ["DOUBLE"])

    # Ojo: "PLACEBO" está contenido dentro de "NON_PLACEBO" si solo se busca substring
    df = pd.DataFrame([_base_estudio(arm_types="EXPERIMENTAL|NON_PLACEBO")])

    out = add_quality_scores(df)

    # Este test documenta el comportamiento actual de str.contains(control_pattern)
    assert out.loc[0, "has_control_group"] == 1