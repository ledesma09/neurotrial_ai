from typing import Literal, Optional
from pydantic import BaseModel, Field


class TrialExtraction(BaseModel):
    """Extracción estructurada de un estudio clínico/abstract para auditoría metodológica."""

    study_id: Optional[str] = Field(
        default=None, description="NCT ID, PMID o identificador corto del estudio si aparece."
    )
    allocation: Literal["RANDOMIZED", "NON_RANDOMIZED", "NA"] = Field(
        default="NA",
        description="Usa 'RANDOMIZED' solo si el estudio indica explícitamente asignación aleatoria; si no, 'NON_RANDOMIZED' o 'NA'.",
    )
    masking: str = Field(
        default="NA",
        description="Nivel de cegamiento/enmascaramiento (ej. 'DOUBLE', 'SINGLE', 'NONE', 'NA').",
    )
    arm_types: Optional[str] = Field(
        default=None,
        description="Tipos de brazos o grupos de comparación separados por coma (ej. 'EXPERIMENTAL, PLACEBO_COMPARATOR', 'ACTIVE_COMPARATOR').",
    )
    enrollment_count: Optional[int] = Field(
        default=None,
        description="Tamaño muestral total reportado (número entero de pacientes/participantes).",
    )
    primary_outcome: Optional[str] = Field(
        default=None,
        description="Desenlace principal reportado; null si no se especifica claramente.",
    )
    primary_outcome_timeframe: Optional[str] = Field(
        default=None,
        description="Ventana de tiempo o seguimiento del desenlace principal (ej. '12 weeks', '24 months'); null si no se reporta.",
    )
    has_results: bool = Field(
        default=False,
        description="True solo si el texto reporta resultados numéricos o hallazgos de desenlace ya obtenidos; False si es protocolo o no reporta resultados.",
    )
    evidence_quote: Optional[str] = Field(
        default=None,
        description="Cita textual breve del abstract/texto que respalda el diseño o tamaño muestral.",
    )
    confidence_notes: Optional[str] = Field(
        default=None,
        description="Notas sobre datos ambiguos o ausentes en el texto.",
    )