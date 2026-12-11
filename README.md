# Clinical Trials Quality Matrix
### Automated Methodological Quality Assessment of Clinical Trials

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Data Source](https://img.shields.io/badge/Data-ClinicalTrials.gov-005A9C)](https://clinicaltrials.gov/)
[![Status](https://img.shields.io/badge/Status-Research%20Project-blue)]()

## Overview

**Clinical Trials Quality Matrix** is a reproducible research project designed to automate the extraction, assessment, and visualization of methodological quality indicators from clinical trial records.

Developed using **Python, FastAPI, and React**, the system retrieves clinical trial data from the [ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api), evaluates predefined methodological criteria, and generates structured outputs for further analysis.

The project combines data extraction, rule-based quality assessment, statistical summaries, and interactive visualization into a single workflow.

### Research Dataset

The initial analysis focuses on **epilepsy clinical trials**, using a dataset of 20 completed interventional studies.

The web application also supports searches across other medical conditions, allowing users to explore and assess additional clinical trial records.

## Key Features

- **Automated Data Extraction:** Retrieves clinical trial records through the ClinicalTrials.gov API.
- **Methodological Quality Assessment:** Evaluates six predefined methodological indicators using a transparent scoring system.
- **Reproducible Research Pipeline:** Preserves raw API responses and query metadata to support reproducibility.
- **Auditable Data Outputs:** Generates structured CSV files containing individual criterion-level results.
- **Automated Reporting:** Produces Markdown reports with descriptive statistics and methodological limitations.
- **Interactive Web Application:** Enables users to search medical conditions, explore study characteristics, and visualize quality indicators.
- **CSV Export:** Allows users to download the complete assessment matrix.

## Methodology

Each clinical trial is evaluated against six methodological criteria. One point is assigned for each criterion fulfilled, resulting in a total score ranging from **0 to 6**.

### Assessment Criteria

| Indicator | Methodological criterion | Operational definition |
|---|---|---|
| `is_randomized` | Randomization | Allocation is classified as `RANDOMIZED`. |
| `is_blinded` | Blinding | Masking is classified as `SINGLE`, `DOUBLE`, `TRIPLE`, or `QUADRUPLE`. |
| `has_control_group` | Control group | At least one study arm includes placebo, active comparator, sham, or no intervention. |
| `has_adequate_sample_size` | Sample size | Enrollment count is greater than or equal to 50 participants. |
| `has_defined_primary_outcome` | Primary outcome | A primary outcome measure and its timeframe are specified. |
| `has_posted_results` | Results reporting | Results have been published in the ClinicalTrials.gov registry. |

### Quality Classification

| Total score | Classification |
|---|---|
| 5–6 | ALTA |
| 3–4 | MEDIA |
| 0–2 | BAJA |

### Methodological Considerations

The assessment follows a transparent, rule-based approach:

1. **Missing information:** Unreported information is classified as not meeting the criterion. Absence of evidence in the registry is not interpreted as evidence of compliance.
2. **Criterion-level traceability:** Each indicator is stored independently as a binary variable (`1` or `0`), allowing users to identify the contribution of each criterion to the final score.
3. **Configurable parameters:** The sample-size threshold and quality classification cutoffs are configurable in `src/config.py`.
4. **Consistent scoring:** All studies are assessed using the same operational definitions.

> **Important:** The scoring system is an exploratory methodological assessment framework. It is not a validated clinical trial quality instrument and should not be interpreted as a substitute for formal risk-of-bias assessment.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Data processing | Python | Data extraction and transformation |
| Data manipulation | Pandas | Structured data processing |
| Data source | ClinicalTrials.gov API v2 | Clinical trial records |
| Backend | FastAPI | REST API |
| Frontend | React | Interactive user interface |
| Build tool | Vite | Frontend development and bundling |
| Data visualization | React components | Charts and analytical summaries |
| Data export | CSV | Auditable research outputs |

## Project Architecture

```text
clinical-trials-quality-matrix/
│
├── data/
│   ├── raw/
│   │   └── estudios_crudos.json
│   └── processed/
│       ├── estudios_extraidos.csv
│       └── matriz_calidad.csv
│
├── output/
│   └── reporte.md
│
├── src/
│   ├── config.py
│   ├── download.py
│   ├── extract.py
│   ├── scoring.py
│   ├── report.py
│   ├── summary.py
│   └── api.py
│
├── frontend/
│   └── src/
│       ├── api/
│       ├── hooks/
│       ├── components/
│       ├── utils/
│       ├── constants.js
│       └── index.css
│
├── main.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.9 or later.
- Node.js 20.19 or later.
- npm.
- Internet connection for live API queries.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/clinical-trials-quality-matrix.git

cd clinical-trials-quality-matrix
```

### 2. Configure the Python environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If PowerShell prevents virtual environment activation, execute:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Running the Research Pipeline

The command-line pipeline processes the raw dataset and generates the assessment matrix and research report.

```bash
python main.py
```

### Generated Outputs

| File | Description |
|---|---|
| `data/processed/estudios_extraidos.csv` | Extracted clinical trial variables. |
| `data/processed/matriz_calidad.csv` | Complete methodological assessment matrix. |
| `output/reporte.md` | Summary statistics, quality distribution, and methodological limitations. |

## Running the Web Application

The application requires two separate terminal sessions.

### Terminal 1: Start the Backend

From the project root, with the Python virtual environment activated:

```bash
uvicorn src.api:app --reload
```

Backend:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Terminal 2: Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

The frontend is configured to communicate with the backend through this local development setup.

### Application Capabilities

The web interface provides:

- Search functionality for medical conditions using English search terms (e.g., epilepsy, hypertension, migraine).
- Summary cards with descriptive statistics.
- Visualization of methodological quality distributions.
- Criterion-level compliance analysis.
- Searchable and filterable clinical trial tables.
- Sorting by study, enrollment count, and quality score.
- Complete CSV export.
- Responsive interface with automatic light and dark themes.

## API Reference

The backend exposes the following endpoint:

```http
GET /api/analysis?condition={condition}&limit={limit}
```

**Parameters:**

| Parameter | Description |
|---|---|
| `condition` | Medical condition or search term. |
| `limit` | Maximum number of studies to retrieve (5–50). |

**Response structure:**

```json
{
  "condition": "epilepsy",
  "summary": {},
  "studies": []
}
```

The response contains the search condition, aggregated indicators, and the methodological assessment of individual clinical trials.

## Reproducibility and Data Management

Reproducibility is a central component of this project.

### Frozen Dataset

The pipeline stores the original API response in:

```text
data/raw/estudios_crudos.json
```

The file includes:

- Original clinical trial records.
- Download timestamp (`downloaded_at_utc`).
- Original query parameters.

When the raw dataset already exists, `main.py` reuses the stored records instead of requesting new data. This ensures consistent results across repeated executions using the same dataset and assessment parameters.

### Updating the Dataset

To retrieve updated records from ClinicalTrials.gov:

1. Delete `data/raw/estudios_crudos.json`.
2. Run the pipeline again:

```bash
python main.py
```

An active internet connection is required.

### Pipeline vs. Web Application

There are two distinct data workflows:

| Feature | Research Pipeline | Web Application |
|---|---|---|
| Data source | Frozen JSON dataset | Live ClinicalTrials.gov API |
| Reproducibility | Fixed dataset | Depends on search date |
| Output | CSV and Markdown | Interactive analysis and CSV |
| Updates | Manual refresh | New query on each search |

Consequently, results generated by the web application may differ from those generated by the frozen research dataset.

## Limitations

Several methodological limitations must be considered when interpreting the results:

- **Registry-based assessment:** The framework evaluates information available in ClinicalTrials.gov rather than examining complete published articles.
- **CONSORT considerations:** CONSORT is primarily a reporting guideline for randomized trials. The present framework does not constitute a formal CONSORT compliance assessment.
- **Risk of bias:** The scoring system is not equivalent to validated risk-of-bias instruments such as RoB 2.
- **Sample-size threshold:** The threshold of 50 participants is an operational decision and does not establish whether a study is statistically adequately powered.
- **Results availability:** Recently completed studies may not yet have posted results, potentially reducing their scores.
- **Study design:** Some criteria, particularly blinding and control-group availability, may not apply to certain study designs.
- **Dataset scope:** The initial dataset of 20 epilepsy trials is exploratory and should not be considered representative of all epilepsy research.
- **Search language:** Search performance is generally better with English-language condition terms.

These limitations should be considered before drawing conclusions about the methodological quality of individual studies or clinical research as a whole.

## Future Development

Potential extensions of the project include:

- Integration of full-text clinical trial publications from PubMed Central.
- More detailed assessment of CONSORT reporting items.
- Automated extraction of methodological information from PDF publications.
- Integration of computer vision models for document and table analysis.
- Workflow orchestration using n8n.
- Automated testing and validation of scoring rules.
- Expansion of the assessment framework to additional medical specialties and clinical conditions.

## Data Source

All clinical trial records are retrieved from:

**[ClinicalTrials.gov – API v2](https://clinicaltrials.gov/data-api/api)**

ClinicalTrials.gov is a public database maintained by the U.S. National Library of Medicine (NLM) at the National Institutes of Health (NIH).

The data are publicly accessible and are provided by study registrants.

## Research and Development

This project explores the intersection of:

- Clinical research methodology.
- Biomedical data science.
- Python-based research automation.
- Healthcare technology.
- Reproducible computational research.

**Clinical Trials Quality Matrix** aims to make structured clinical trial information easier to explore, assess, and audit through transparent computational methods.

Python 3.14 was the version used for this project. 
---

*Developed as an independent biomedical data science research project.*
