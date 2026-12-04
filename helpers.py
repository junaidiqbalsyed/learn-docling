"""Small shared helpers so the notebooks can focus on the idea being taught."""

import json
import os
import re
import warnings
import zlib
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from transformers.utils import logging as transformers_logging

load_dotenv(".env", override=True)

# Progress bars are Jupyter widgets, which show as "Could not render content" in some editors.
transformers_logging.disable_progress_bar()
# Harmless warnings raised inside rapidocr and torch.
warnings.filterwarnings("ignore", message=".*invalid escape sequence")
warnings.filterwarnings("ignore", message="Using padding='same'")
# Raised when a table header is too long to repeat on each chunk (explained in notebook-07).
warnings.filterwarnings("ignore", message="Chunks prefix is too long")

PDF_DIR = Path("pdf")
MODELS_DIR = Path("models")
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

PDFS = sorted(PDF_DIR.glob("*.pdf"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-6-luna")      # writes the answers
JUDGE_MODEL = os.getenv("JUDGE_MODEL", CHAT_MODEL)   # grades them


def make_converter(**pipeline_kwargs):
    """A PDF converter that only uses the models cached in ./models."""
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    options = PdfPipelineOptions(artifacts_path=MODELS_DIR, **pipeline_kwargs)
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )


def load_documents():
    """Return {file_stem: DoclingDocument}. Converts once, then reuses the saved JSON.

    All sample PDFs are digital, so OCR is off here (see notebook-02 for why).
    """
    from docling.datamodel.pipeline_options import HeadingHierarchyOptions
    from docling_core.types.doc import DoclingDocument

    cache = OUT / "documents"
    cache.mkdir(exist_ok=True)
    converter, docs = None, {}
    for pdf in PDFS:
        target = cache / f"{pdf.stem}.json"
        if not target.exists():
            converter = converter or make_converter(
                do_ocr=False,
                heading_hierarchy_options=HeadingHierarchyOptions(enabled=True),
            )
            converter.convert(pdf).document.save_as_json(target)
        docs[pdf.stem] = DoclingDocument.load_from_json(target)
    return docs


def get_llm():
    """OpenAI SDK client routed through the Databricks AI Gateway. No keys in code."""
    from databricks.sdk import WorkspaceClient
    from openai import OpenAI

    workspace = WorkspaceClient()
    token = workspace.config.authenticate()["Authorization"].removeprefix("Bearer ")
    return OpenAI(
        api_key=token,
        base_url=os.environ["BASE_URL"],
        default_headers=json.loads(os.environ["DEFAULT_HEADERS"]),
    )


def embed(llm, texts, batch_size=64):
    """Embed texts in batches. Returns (vectors, total_tokens)."""
    vectors, tokens = [], 0
    for start in range(0, len(texts), batch_size):
        response = llm.embeddings.create(
            model=EMBED_MODEL, input=texts[start : start + batch_size]
        )
        vectors += [row.embedding for row in sorted(response.data, key=lambda r: r.index)]
        tokens += response.usage.total_tokens
    return vectors, tokens


def get_qdrant():
    """Qdrant server if QDRANT_URL is set, otherwise an on-disk local instance."""
    from qdrant_client import QdrantClient

    if os.getenv("QDRANT_URL"):
        return QdrantClient(url=os.environ["QDRANT_URL"], api_key=os.getenv("QDRANT_API_KEY"))
    return QdrantClient(path=str(OUT / "qdrant"))


def sparse_vector(text):
    """A tiny BM25-style sparse vector. No model needed; Qdrant applies IDF."""
    from qdrant_client import models

    weights = {}
    for word, tf in Counter(re.findall(r"[a-z0-9]+", text.lower())).items():
        index = zlib.crc32(word.encode())
        weights[index] = weights.get(index, 0.0) + tf * 2.2 / (tf + 1.2)
    return models.SparseVector(indices=list(weights), values=list(weights.values()))
