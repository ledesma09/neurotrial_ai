# neurotrial_ai
### Hybrid Clinical Trial Methodological Auditing & Nora AI Assistant

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Google GenAI](https://img.shields.io/badge/AI-Google%20GenAI%20SDK-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Data Source](https://img.shields.io/badge/Data-ClinicalTrials.gov-005A9C)](https://clinicaltrials.gov/)
[![Status](https://img.shields.io/badge/Status-Research%20%26%20AI%20Project-blue)]()

## Overview

**neurotrial_ai** is a hybrid biomedical data science and clinical research auditing system that combines **structured LLM extraction (Google GenAI SDK + Pydantic)**, **rule-based methodological scoring**, and an **interactive React workspace featuring Nora**, an AI methodological auditing assistant.

Developed using **Python, FastAPI, Google GenAI, and React**, the platform supports two complementary workflows:

1. **ClinicalTrials.gov Registry Analysis:** Retrieves clinical trial records from the [ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api), evaluates predefined methodological criteria, and generates descriptive statistics and visual summaries.
2. **Nora · Clinical AI Workspace:** Extracts structured methodological variables directly from pasted clinical abstracts or uploaded files (`.txt`, `.md`, `.csv`, `.json`), cites supporting verbatim evidence (`evidence_quote`), applies deterministic quality scoring, and allows interactive follow-up Q&A with **Nora**.

## Key Features

- **Structured AI Extraction (`src/ai_extractor.py` & `src/schemas.py`):** Uses `google-genai` (`gemini-3.5-flash-lite`) with strict Pydantic schemas (`TrialExtraction`) to extract design attributes (`allocation`, `masking`, `enrollment_count`, `has_control_group`, `has_defined_primary_outcome`, `has_posted_results`, `evidence_quote`, and `confidence_notes`) from unstructured clinical text.
- **Deterministic Methodological Scoring (`src/scoring.py`):** Evaluates both registry studies and AI-extracted records under transparent, auditable rules (`0–6` score and `ALTA`, `MEDIA`, `BAJA` classification) so the LLM extracts evidence while scoring remains reproducible.
- **REST API with FastAPI (`src/api.py`):** Exposes `GET /api/analysis`, `POST /api/ai-extract`, and `POST /api/ai-chat` with CORS enabled for local frontend integration.
- **Nora AI Workspace (`frontend/src/App.jsx`):**
  - Mode switcher between **ClinicalTrials.gov** and **Nora · IA Clínica**.
  - Light, futuristic workspace theme with a custom SVG emblem and one-time welcome animation/voice prompt on first visit.
  - Direct abstract input and file upload (`.txt`, `.md`, `.csv`, `.json`).
  - Verbatim evidence quote highlighting (`evidence_quote`) and contextual conversational chat with Nora (`POST /api/ai-chat`).
  - Summary cards, distribution charts, filterable study tables, and CSV export.

## Methodology

Each clinical trial (whether retrieved from ClinicalTrials.gov or extracted by Nora from a clinical abstract) is evaluated against six methodological criteria. One point is assigned for each criterion fulfilled, yielding a total score from **0 to 6**.

### Assessment Criteria

| Indicator | Methodological criterion | Operational definition |
|---|---|---|
| `is_randomized` | Randomization | Allocation is classified as `RANDOMIZED`. |
| `is_blinded` | Blinding | Masking is classified as `SINGLE`, `DOUBLE`, `TRIPLE`, or `QUADRUPLE`. |
| `has_control_group` | Control group | At least one study arm includes placebo, active comparator, sham, or no intervention. |
| `has_adequate_sample_size` | Sample size | Enrollment count meets or exceeds the configured threshold (`src/config.py`). |
| `has_defined_primary_outcome` | Primary outcome | A primary outcome measure and its timeframe are specified. |
| `has_posted_results` | Results reporting | Study results have been posted or explicitly reported. |

### Quality Classification

| Total score | Classification |
|---|---|
| 5–6 | ALTA |
| 3–4 | MEDIA |
| 0–2 | BAJA |

### Methodological Principles

1. **No hallucinated compliance:** Unreported information in an abstract or registry record is mapped to `null` / `False` and scored as `0`. Absence of evidence is never treated as fulfillment.
2. **Traceable evidence:** When extracting from text with Gemini, Nora records a verbatim `evidence_quote` supporting the extracted variables.
3. **Separation of concerns:** The LLM handles structured information extraction and conversational explanation; `src/scoring.py` handles all numerical scoring deterministically.

> **Important:** This scoring framework is an exploratory methodological assessment aid. It is not a validated clinical trial quality instrument and does not replace formal risk-of-bias tools (such as RoB 2) or full CONSORT evaluation.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Language & Processing | Python, Pandas | Data normalization and tabular scoring |
| Generative AI & Validation | Google GenAI SDK, Pydantic | Structured clinical extraction and conversational assistant |
| Registry Data Source | ClinicalTrials.gov API v2 | Live clinical trial retrieval |
| Backend API | FastAPI, Uvicorn | REST endpoints for registry analysis, AI extraction, and chat |
| Frontend | React, Vite | Interactive UI, charts, file upload, and Nora chat workspace |
| Testing | Pytest | Automated verification of scoring and extraction logic |

## Project Architecture

```text
neurotrial_ai/
├── data/
│   ├── raw/                     # Cached raw registry JSON responses
│   └── processed/               # Generated CSV matrices
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client helpers
│   │   ├── components/          # SummaryCards, CriteriaChart, QualityDistribution, StudiesTable, SearchBar, DownloadCsvButton
│   │   ├── hooks/               # useAnalysis hook for ClinicalTrials.gov queries
│   │   ├── App.jsx              # Main application, mode switcher, AI extractor, and Nora chat
│   │   └── index.css            # Base styles and Nora light futuristic theme
│   ├── index.html
│   └── package.json
├── src/
│   ├── __init__.py
│   ├── ai_extractor.py          # Gemini client, structured extraction, and DataFrame scoring
│   ├── api.py                   # FastAPI application (/api/analysis, /api/ai-extract, /api/ai-chat)
│   ├── config.py                # Thresholds and default parameters
│   ├── download.py              # ClinicalTrials.gov API v2 client
│   ├── extract.py               # Registry record normalization
│   ├── report.py                # Automated Markdown report generator
│   ├── schemas.py               # Pydantic schemas (TrialExtraction)
│   ├── scoring.py               # Deterministic methodological quality scoring
│   └── summary.py               # Aggregated metrics builder
├── test/
│   └── test_scoring.py          # Unit tests
├── .env.example                 # Template for GEMINI_API_KEY
├── .gitignore
├── main.py                      # CLI pipeline entry point
├── requirements.txt             # Python dependencies
└── README.md

Installation and Setup
Prerequisites
Python 3.10 or later

Node.js 20.19 or later & npm

A valid Gemini API key from Google AI Studio

1. Clone the repository
Bash
git clone [https://github.com/YOUR-USERNAME/neurotrial_ai.git](https://github.com/YOUR-USERNAME/neurotrial_ai.git)
cd neurotrial_ai
2. Configure the Python environment
Windows (PowerShell):

PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
macOS / Linux:

Bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
3. Configure Environment Variables
Create a .env file in the root directory (neurotrial_ai/.env) based on .env.example:

Fragmento de código
GEMINI_API_KEY=your_gemini_api_key_here
(Never commit .env or real API keys to version control.)

4. Install Frontend Dependencies
Bash
cd frontend
npm install
cd ..
Running the Application
Start the backend and frontend in two separate terminal sessions.

Terminal 1: FastAPI Backend (http://127.0.0.1:8000)
From the project root with .venv activated:

PowerShell
python -m uvicorn src.api:app --reload --port 8000
Interactive API docs (Swagger UI) are available at http://127.0.0.1:8000/docs.

Terminal 2: React Frontend (http://localhost:5173)
PowerShell
cd frontend
npm run dev
API Reference
1. Registry Condition Analysis
HTTP
GET /api/analysis?condition={condition}&limit={limit}
Retrieves studies from ClinicalTrials.gov for condition (e.g., epilepsy) and returns condition, summary, and studies.

2. Structured AI Abstract Extraction
HTTP
POST /api/ai-extract
Content-Type: application/json
Request body:

JSON
{
  "texts": [
    "A randomized, double-blind, placebo-controlled trial evaluated levetiracetam in 180 adults with focal epilepsy over 12 weeks..."
  ],
  "condition": "Epilepsy"
}
Response: Returns condition, summary, and studies (including extracted variables, quality_score, quality_category, evidence_quote, and confidence_notes).

3. Conversational Follow-up with Nora
HTTP
POST /api/ai-chat
Content-Type: application/json
Request body:

JSON
{
  "message": "¿Qué limitaciones metodológicas observas en este abstract?",
  "context_text": "...",
  "history": []
}
Response:

JSON
{
  "reply": "..."
}
Limitations
Abstract vs. full-text articles: Abstracts often omit details such as allocation concealment, exact attrition, or secondary endpoints that appear in full-text CONSORT reports.

Exploratory scoring: The 0–6 score is an automated screening metric and does not substitute formal risk-of-bias assessment (RoB 2).

Browser speech/audio permissions: Nora's welcome chime and speech prompt rely on native Web Audio and Web Speech APIs, which depend on browser autoplay policies and installed system voices.

Developed by Esmerlyn Ledesma Mateo — integrating biomedical data science, software engineering, and clinical research methodology.