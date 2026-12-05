# Revision notes: hybrid table extraction (digital PDF)

## One-line answer

> I extract a digital PDF with Docling with OCR off, since the text is already in the file. I remove repeated headers, send each table's Markdown to an LLM to fix structure only, and reject any output that changes the words. Then I join tables split across pages using their positions, and export the result.

## Pipeline

```
PDF
 → Docling (layout model + TableFormer + cell matching, OCR off)
 → remove repeated headers and footers
 → each table as Markdown → LLM → word check → dictionary
 → join tables split across pages
 → export Markdown with the fixed tables → outputs/03_final.md
```

## Steps

| Step | What happens |
|---|---|
| 1. Extract | OCR off. The **layout model** finds *where* the tables are, **TableFormer** works out rows and columns, **cell matching** fills the cells with the PDF's own text. |
| 2. Headers and footers | `drop_repeated_headers` moves repeated items to the "furniture" layer, so they aren't exported. One copy of the top header stays on page 1. |
| 3. Loop over tables | Each table in `doc.tables` is exported as Markdown text. |
| 4. LLM repair | Text in, text out, no images. The prompt allows structure fixes only. |
| 5. Check and store | Stored in a dictionary keyed by `table.self_ref`. The LLM version is kept only if `same_words` passes, otherwise the original stays. |
| 6. Join split tables | Done in code, not by the LLM: page number, position on the page and column count (`join_split_tables`). |
| 7. Export | Fixed tables replace the originals in the exported Markdown only. The `doc` object is unchanged. |

## Key settings

```python
make_converter(
    do_ocr=False,
    table_structure_options=TableStructureOptions(
        mode=TableFormerMode.ACCURATE, do_cell_matching=True
    ),
)
```

## Likely interview questions

**Why OCR off?** A digital PDF already contains its text. OCR is for scanned pages.

**Why Docling and not plain pypdf?** pypdf gives text. Docling also gives layout, reading order and table structure, even with OCR off.

**Why not a vision model for the tables?** On this PDF, vision changed some emails and spellings. Text-only repair fixed the misplaced district without changing any words.

**Does Docling join tables split across pages?** Not in the version used here (2.156.0), so it is done in code.

## Limits

- The word check catches added, removed or changed words, **not** a value moved into the wrong row.
- The LLM never sees the page layout.
- A badly collapsed table may still need a vision model.
- The join rules were tuned on one policy PDF; test them on other documents.
- Spot-check important tables.
