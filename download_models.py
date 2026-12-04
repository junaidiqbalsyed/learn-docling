"""Download the Docling models used by the notebooks (about 1.3 GB).

    uv run python download_models.py          # into ./models
    uv run python download_models.py other/   # somewhere else

Files already present are not downloaded again.
"""

import sys
from pathlib import Path

from docling.utils.model_downloader import download_models

target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "models"

download_models(
    output_dir=target,
    progress=True,
    with_layout=True,               # layout detection (PyTorch and ONNX)
    with_tableformer=True,          # table structure (accurate and fast)
    with_code_formula=True,         # code and formula enrichment (notebook-06)
    with_picture_classifier=True,   # picture classification (notebook-06)
    with_rapidocr=True,             # OCR (ONNX and PyTorch)
)
print(f"Models are ready in {target}")
