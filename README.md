# Learn Docling (PDF only)

Hands-on notebooks that take PDFs through Docling: conversion, OCR, tables, serialisation, chunking, Qdrant, RAG with the OpenAI SDK and evaluation.

## Setup
You need [uv](https://docs.astral.sh/uv/) and Docker. Notebooks 08 and 09 also need a Databricks workspace with an AI Gateway provider service.

```bash
git clone https://github.com/junaidiqbalsyed/learn-docling.git
cd learn-docling
uv sync                              # install dependencies
uv run python download_models.py     # fetch the models into models/ (about 1.3 GB, once)
cp .env.example .env                 # fill in the <placeholders>
docker compose up -d                 # local Qdrant
uv run python download_models.py     # download the models
```

Then open the notebooks from the project root with `.venv` as the kernel.

- Models are not stored in this repository. `download_models.py` gets them from their publishers.
- Notebooks 01 to 07 run locally without Databricks.
- Notebook 06 draws its test page with macOS fonts.

## Notebooks

| Notebook | Topic |
|---|---|
| notebook-01 | Fundamentals, `DoclingDocument`, layout visualisation |
| notebook-02 | OCR off, default, full page, RapidOCR tuning |
| notebook-03 | Table structure, merged cells, quality checks, page-split tables |
| notebook-04 | Serialisation and custom serializers |
| notebook-05 | Batch conversion to Markdown |
| notebook-06 | Enrichment, confidence, profiling, optimisation |
| notebook-07 | Chunking strategies |
| notebook-08 | Embeddings, CSV, Qdrant, indexing |
| notebook-09 | Hybrid retrieval, reranking, RAG, 30-question golden set, DeepEval metrics |
| notebook-10 | Interview prep |

## Run
Open from the project root with `.venv` as the kernel. Run 07 before 08, and 08 before 09.

- Docling models are loaded from `models/`.
- `.env` (never commit it): `BASE_URL`, `DEFAULT_HEADERS`, `DATABRICKS_HOST`, `DATABRICKS_CONFIG_PROFILE`, `CHAT_MODEL`, `JUDGE_MODEL`, `EMBED_MODEL`, `QDRANT_URL`, `QDRANT_API_KEY`.
- Databricks authentication comes from your CLI profile.
- Qdrant: `docker compose up -d`, dashboard at http://localhost:6333/dashboard. Needed before notebooks 08 and 09.
- Results (CSV, Markdown, JSON) are written to `outputs/`.

`helpers.py` holds the shared setup.

## Evaluation assets
- `golden/golden_set.csv`: 30 questions (10 easy, 10 medium, 10 hard). Drafted by an AI assistant from the PDFs: have a subject expert review them.
- `images/`: diagrams used in notebook-09 (`python images/make_diagrams.py` redraws them) and result charts.
- `DEEPEVAL_TELEMETRY_OPT_OUT="YES"` in `.env` keeps DeepEval telemetry off.

## Models and documents
`download_models.py` uses Docling's own downloader. Each model keeps its publisher's licence.

| Folder in `models/` | Used for | Licence |
|---|---|---|
| `docling-layout-heron`, `docling-layout-heron-onnx` | layout detection | Apache 2.0 |
| `docling-models` | table structure | CDLA Permissive 2.0 |
| `CodeFormulaV2` | code and formulas | CDLA Permissive 2.0 |
| `DocumentFigureClassifier-v2.5` | picture classification | MIT |
| `RapidOcr` | OCR ([PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) models via [RapidOCR](https://github.com/RapidAI/RapidOCR)) | Apache 2.0 |

The PDFs in `pdf/` are HDFC ERGO motor insurance policy wordings. They belong to the insurer and are included only as learning samples. This project is not affiliated with or endorsed by HDFC ERGO.

## License
The code and notebooks are released under the [MIT License](LICENSE). It does not cover the PDFs in `pdf/`, text quoted from them (in notebook outputs and `golden/`), or the downloaded models, which stay under their owners' terms.
