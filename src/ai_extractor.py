import os
from typing import Iterable, List, Optional

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.schemas import TrialExtraction
from src.scoring import add_quality_scores

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """Eres un asistente de investigación clínica especializado en ensayos y estudios sobre epilepsia.
Extrae ÚNICAMENTE información explícita del texto proporcionado.
Reglas estrictas:
1. Nunca inventes ni asumas datos faltantes: usa null o 'NA' cuando el texto no lo especifique.
2. 'has_results' debe ser False si solo se describe el diseño/protocolo o no hay resultados reportados.
3. Incluye en 'evidence_quote' un fragmento literal corto del texto como respaldo auditable."""


def get_gemini_client(api_key: Optional[str] = None) -> genai.Client:
    """Crea el cliente de Google GenAI usando GEMINI_API_KEY del entorno o argumento."""
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError(
            "Falta GEMINI_API_KEY. Configúrala en tu archivo .env o variable de entorno."
        )
    return genai.Client(api_key=key)


def extract_trial_from_text(
    text: str,
    model: str = DEFAULT_MODEL,
    client: Optional[genai.Client] = None,
) -> TrialExtraction:
    """Extrae variables metodológicas estructuradas desde un abstract o texto clínico."""
    if not text or not text.strip():
        raise ValueError("El texto clínico de entrada está vacío.")

    ai_client = client or get_gemini_client()
    response = ai_client.models.generate_content(
    model=model,
    contents=text,
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        response_schema=TrialExtraction,
    ),
)

    if response.parsed is not None:
        return response.parsed

    return TrialExtraction.model_validate_json(response.text)


def extractions_to_dataframe(extractions: Iterable[TrialExtraction]) -> pd.DataFrame:
    """Convierte una lista de TrialExtraction al DataFrame que espera scoring.py."""
    rows = [item.model_dump() for item in extractions]
    if not rows:
        return pd.DataFrame(
            columns=[
                "study_id",
                "allocation",
                "masking",
                "arm_types",
                "enrollment_count",
                "primary_outcome",
                "primary_outcome_timeframe",
                "has_results",
                "evidence_quote",
                "confidence_notes",
            ]
        )
    return pd.DataFrame(rows)


def score_texts_with_ai(
    texts: List[str],
    model: str = DEFAULT_MODEL,
    client: Optional[genai.Client] = None,
) -> pd.DataFrame:
    """Flujo completo: textos clínicos -> extracción con IA -> matriz de calidad en scoring.py."""
    ai_client = client or get_gemini_client()
    extractions = [
        extract_trial_from_text(text=t, model=model, client=ai_client) for t in texts
    ]
    df = extractions_to_dataframe(extractions)
    return add_quality_scores(df)