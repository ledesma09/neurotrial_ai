"""Configuración central del proyecto."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
RAW_STUDIES_FILE = RAW_DATA_DIR / "estudios_crudos.json"

# --- API de ClinicalTrials.gov (v2) --------------------------------------
API_URL = "https://clinicaltrials.gov/api/v2/studies"
REQUEST_TIMEOUT_SECONDS = 30

# --- Criterios de búsqueda -----------------------------------------------
CONDITION = "epilepsy"
NUM_STUDIES = 20
OVERALL_STATUS = "COMPLETED"
ADVANCED_FILTER = "AREA[StudyType]INTERVENTIONAL"
# Los más recientemente publicados primero.
SORT_ORDER = "StudyFirstPostDate:desc"

# --- Salidas procesadas ---------------------------------------------------
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
EXTRACTED_CSV_FILE = PROCESSED_DATA_DIR / "estudios_extraidos.csv"

# --- Criterios de calidad metodológica -------------------------------------
MIN_SAMPLE_SIZE = 50

# Niveles de enmascaramiento que consideramos "cegamiento".
BLINDED_MASKING_LEVELS = ("SINGLE", "DOUBLE", "TRIPLE", "QUADRUPLE")

# Tipos de brazo que cuentan como grupo control.
CONTROL_ARM_TYPES = (
    "PLACEBO_COMPARATOR",
    "ACTIVE_COMPARATOR",
    "SHAM_COMPARATOR",
    "NO_INTERVENTION",
)

# Puntaje mínimo (de 6) para cada categoría de calidad.
HIGH_QUALITY_MIN_SCORE = 5
MEDIUM_QUALITY_MIN_SCORE = 3

QUALITY_MATRIX_CSV_FILE = PROCESSED_DATA_DIR / "matriz_calidad.csv"

# --- Reporte ---------------------------------------------------------------
OUTPUT_DIR = PROJECT_ROOT / "output"
REPORT_FILE = OUTPUT_DIR / "reporte.md"