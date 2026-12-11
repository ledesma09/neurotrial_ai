"""API web que expone el pipeline de calidad metodológica.
Reutiliza los mismos módulos que main.py (descarga, extracción y
puntaje); esta capa solo traduce peticiones HTTP a llamadas a esas funciones.
"""

import json
import logging

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src import config
from src.ai_extractor import score_texts_with_ai
from src.download import fetch_studies
from src.extract import studies_to_dataframe
from src.scoring import add_quality_scores
from src.summary import build_summary

logger = logging.getLogger(__name__)

# Direcciones desde las que el navegador puede llamar a esta API (el frontend).
ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

app = FastAPI(title="Calidad metodológica de ensayos clínicos", version="1.0.0")

# CORS: por seguridad, el navegador bloquea peticiones entre "orígenes"
# distintos (React en :5173, API en :8000) salvo que el servidor lo permita.
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AITextAnalysisRequest(BaseModel):
    texts: list[str] = Field(
        ..., min_length=1, description="Abstracts o textos clínicos a analizar."
    )
    condition: str = Field(
        default="Epilepsy", description="Etiqueta de condición para el reporte."
    )


@app.get("/api/analysis")
def get_analysis(
    condition: str = Query(
        ..., min_length=2, max_length=80, description="Condición médica a buscar."
    ),
    limit: int = Query(
        config.NUM_STUDIES, ge=5, le=50, description="Número de estudios a analizar."
    ),
) -> dict:
    """Descarga estudios de una condición y devuelve su matriz de calidad."""
    try:
        studies = fetch_studies(condition, limit)
    except requests.RequestException as error:
        logger.error("Falló la consulta a ClinicalTrials.gov: %s", error)
        raise HTTPException(
            status_code=502, detail="No se pudo consultar ClinicalTrials.gov."
        ) from error

    if not studies:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontraron estudios para '{condition}'.",
        )

    matrix = add_quality_scores(studies_to_dataframe(studies))
    return {
        "condition": condition,
        "summary": build_summary(matrix),
        # to_json convierte los valores vacíos (NaN) en null, válido en JSON.
        "studies": json.loads(matrix.to_json(orient="records")),
    }


@app.post("/api/ai-extract")
def analyze_texts_with_ai(payload: AITextAnalysisRequest) -> dict:
    """Extrae variables clínicas con IA y calcula la matriz de calidad metodológica."""
    cleaned_texts = [t.strip() for t in payload.texts if t and t.strip()]
    if not cleaned_texts:
        raise HTTPException(
            status_code=400,
            detail="Debes enviar al menos un texto clínico no vacío.",
        )

    try:
        matrix = score_texts_with_ai(cleaned_texts)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("Error durante la extracción con IA: %s", error)
        raise HTTPException(
            status_code=502,
            detail="Falló la extracción con el modelo de IA.",
        ) from error

    return {
        "condition": payload.condition,
        "summary": build_summary(matrix),
        "studies": json.loads(matrix.to_json(orient="records")),
    }

class AIChatMessage(BaseModel):
    role: str
    content: str


class AIChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Pregunta del usuario para Nora.")
    context_text: str = Field(default="", description="Abstract o texto del estudio analizado.")
    history: list[AIChatMessage] = Field(default_factory=list)


@app.post("/api/ai-chat")
def chat_with_nora(payload: AIChatRequest) -> dict:
    """Conversa con Nora sobre metodología de ensayos clínicos y el abstract cargado."""
    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Escribe una pregunta para Nora.")

    try:
        from google.genai import types
        from src.ai_extractor import DEFAULT_MODEL, get_gemini_client

        client = get_gemini_client()
        system_prompt = (
            "Eres Nora, una asistente experta en metodología de ensayos clínicos, "
            "bioestadística y neurología/epilepsia dentro de neurotrial_ai. "
            "Responde en español de forma clara, rigurosa y concisa. "
            "Si se proporciona un contexto de estudio clínico, básate en él y aclara "
            "cuando un dato no esté reportado en el texto."
        )

        prompt_parts = [system_prompt]
        if payload.context_text.strip():
            prompt_parts.append(f"Contexto del estudio:\n{payload.context_text.strip()}")
        if payload.history:
            recent = payload.history[-6:]
            formatted_hist = "\n".join(
                f"{'Usuario' if m.role == 'user' else 'Nora'}: {m.content}" for m in recent
            )
            prompt_parts.append(f"Historial reciente:\n{formatted_hist}")
        prompt_parts.append(f"Pregunta actual del usuario: {user_msg}")

        response = client.models.generate_content(
            model=DEFAULT_MODEL,
            contents="\n\n".join(prompt_parts),
            config=types.GenerateContentConfig(),
        )
        reply = (response.text or "").strip() or "No pude generar una respuesta en este momento."
        return {"reply": reply}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        logger.error("Error en chat con Nora: %s", error)
        raise HTTPException(
            status_code=502,
            detail="No se pudo conectar con Nora en este momento.",
        ) from error