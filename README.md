# PPT-to-Ebook Converter

<p align="center">
  <img src="hero_banner.svg" alt="PPT-to-Ebook Converter Banner" width="100%" />
</p>

An academic publishing pipeline that transforms fragmented lecture presentations (`.pptx` and `.pdf`) into publication-grade Microsoft Word textbooks (`.docx`) with **native OpenXML Math (OMML)**, **PIL-gated diagram density**, **4 shaded pedagogical callout variants**, and **Wiley-style Georgia typography**.

---

## Architecture Explainer

<p align="center">
  <img src="explainer_preview.gif" alt="4:3 Ligne-Claire Architecture Explainer Preview" width="640" />
</p>

> Full `1280×960` @ 30 fps Ligne-Claire Ink Story video with handpan audio: [`explainer_demo.mp4`](explainer_demo.mp4)

---

## System Architecture

<p align="center">
  <img src="architecture_diagram.svg" alt="4-Stage PPT-to-Ebook Architecture" width="100%" />
</p>

1. **Stage 1 — Resilient OpenXML Extraction ([`extractor_interface.py`](extractor_interface.py)):**  
   Parses `.pptx` archives directly via `zipfile` + `xml.etree.ElementTree` (`ppt/slides/slide*.xml` and `_rels/*.rels`) with zero COM or schema-mismatch dependencies. Extracts slide titles, deduplicated body paragraphs, faculty `speaker_notes`, and embedded `media/` diagrams, with a `pypdf` fallback for PDF decks.
2. **Stage 2 — Pedagogical Narrative & Callouts ([`ebook_builder_interface.py`](ebook_builder_interface.py)):**  
   Structures extracted slides into modular `ChapterSpec` units featuring Chapter Learning Objectives, 4 shaded 1-cell callout table variants (`concept`, `clinical`, `faculty`, `practice`), Chapter Summaries, and Self-Assessment Review Questions.
3. **Stage 3 — Native Word OMML Math ([`omml_math_spec.py`](omml_math_spec.py)):**  
   Tokenizes inline (`$...$`) and display (`$$...$$`) LaTeX, compiles via `latex2mathml` → `mathml2omml`, patches the malformed `</m:groupChr>` closing tag inside `<m:groupChrPr>` blocks, injects the mandatory `xmlns:m` namespace, and appends live `<m:oMath>` nodes directly to Word paragraphs.
4. **Stage 4 — Publication-Grade DOCX Styling ([`docx_style_spec.json`](docx_style_spec.json)):**  
   Enforces `Georgia` typography (`10.5 pt` justified body, `1.18` line spacing, Navy `#1B365D` & Amber `#C29B38` accents), `1.0 in` margins, running headers/footers, and PIL image gating (`≥ 120×80 px`, `PNG`/`JPEG`/`JPG`/`WEBP`, scaled to `5.4 in`).

---

## Observed Pipeline Benchmarks

<p align="center">
  <img src="pipeline_metrics.svg" alt="Observed Pipeline Metrics" width="100%" />
</p>

| Metric | Observed Value | Source |
| :--- | :--- | :--- |
| **Course Decks Processed** | `4` `.pptx` decks (`238` slides total) | [`benchmark_summary.json`](benchmark_summary.json) |
| **Slide Images & Media Pool** | `140` slide image refs / `277` cataloged media assets | [`benchmark_summary.json`](benchmark_summary.json) |
| **Speaker Notes Extracted** | `7` faculty note slides | [`benchmark_summary.json`](benchmark_summary.json) |
| **Modular Textbook Output** | `16.10 MB` (`6` chapters, `418` paragraphs, `15` tables) | [`benchmark_summary.json`](benchmark_summary.json) |
| **Wiley-Style Edition Output** | `10.25 MB` (`164` styles, `227` paragraphs, `30` tables) | [`benchmark_summary.json`](benchmark_summary.json) |

---

## Repository Contents

| File | Purpose |
| :--- | :--- |
| [`extractor_interface.py`](extractor_interface.py) | Sanitized OpenXML `.pptx` extractor & JSON inventory exporter |
| [`ebook_builder_interface.py`](ebook_builder_interface.py) | Modular DOCX builder protocol, callout tokens & PIL figure gate |
| [`omml_math_spec.py`](omml_math_spec.py) | LaTeX → MathML → patched Word `<m:oMath>` compiler & tokenizer |
| [`docx_style_spec.json`](docx_style_spec.json) | Complete typography, palette, margin & callout layout specification |
| [`sample_chapter_excerpt.md`](sample_chapter_excerpt.md) | Sanitized sample chapter output with OMML math & callout structure |
| [`benchmark_summary.json`](benchmark_summary.json) | Real observed slide, media & DOCX generation metrics |
| [`requirements.txt`](requirements.txt) | Python dependencies (`python-docx`, `pypdf`, `Pillow`, `latex2mathml`, `mathml2omml`) |
| [`hero_banner.svg`](hero_banner.svg) | Ligne-Claire repository hero banner |
| [`architecture_diagram.svg`](architecture_diagram.svg) | 4-stage pipeline architecture diagram |
| [`pipeline_metrics.svg`](pipeline_metrics.svg) | Observed deck & DOCX edition comparison chart |
| [`explainer_demo.mp4`](explainer_demo.mp4) | 4:3 (`1280×960` @ 30 fps) Ligne-Claire Ink Story explainer video |
| [`explainer_preview.gif`](explainer_preview.gif) | `640×480` animated preview (every 10th frame) |

---

## Quick Start

```bash
pip install -r requirements.txt
```

```python
from pathlib import Path
from extractor_interface import OpenXMLPptxExtractor, export_deck_json
from omml_math_spec import latex_to_omml_xml

extractor = OpenXMLPptxExtractor()
deck = extractor.extract(Path("lecture_slides.pptx"), media_dir=Path("media"))
export_deck_json([deck], Path("extracted_course_data.json"))

omml_xml = latex_to_omml_xml(r"$$AL = \sum_{i=1}^{N} \mathbb{I}(x_i \ge \tau_{i,75})$$")
```

---

## License

Released under the [MIT License](LICENSE).
