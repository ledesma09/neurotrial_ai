"""Aqui se descargan estudios desde la API v2 de ClinicalTrials.gov.
Este módulo solo se encarga de DESCARGAR y GUARDAR datos crudos."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

from src import config

logger = logging.getLogger(__name__)


def build_query_params(
    condition: str = config.CONDITION,
    max_studies: int = config.NUM_STUDIES,
) -> dict:
    
    return {
        "query.cond": condition,
        "filter.overallStatus": config.OVERALL_STATUS,
        "filter.advanced": config.ADVANCED_FILTER,
        "sort": config.SORT_ORDER,
        "pageSize": max_studies,
        "format": "json",
    }


def fetch_studies(
    condition: str = config.CONDITION,
    max_studies: int = config.NUM_STUDIES,
) -> list[dict]:
    """Consulta la API y devuelve la lista de estudios (cada uno es un dict)."""
    params = build_query_params(condition, max_studies)
    logger.info("Consultando ClinicalTrials.gov con parámetros: %s", params)

    response = requests.get(
        config.API_URL,
        params=params,
        timeout=config.REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()  # lanza un error si la API respondió 4xx/5xx

    studies = response.json()["studies"]
    logger.info("Se descargaron %d estudios.", len(studies))
    return studies


    """ Aqui se guardan los estudios crudos junto con metadatos de la descarga.
    """

def save_raw_studies(studies: list[dict], output_path: Path) -> Path:
    payload = {
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "query_params": build_query_params(),
        "studies": studies,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    logger.info("Datos crudos guardados en %s", output_path)
    return output_path