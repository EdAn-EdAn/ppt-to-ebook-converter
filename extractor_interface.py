"""
extractor_interface.py
Sanitized public interface for Stage 1: Resilient PPTX/PDF Slide & Media Extraction.
Uses raw OpenXML ZIP parsing for .pptx (zero COM/schema-mismatch dependencies)
and pypdf for .pdf decks.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Protocol
import json
import re
import xml.etree.ElementTree as ET
import zipfile


OPENXML_NAMESPACES: Dict[str, str] = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}


@dataclass
class ExtractedSlide:
    """Normalized representation of a single presentation slide or PDF page."""

    slide_number: int
    title: str
    paragraphs: List[str] = field(default_factory=list)
    speaker_notes: str = ""
    images: List[str] = field(default_factory=list)


@dataclass
class ExtractedDeck:
    """Structured output for a complete presentation deck."""

    source_file: str
    title: str
    slides: List[ExtractedSlide] = field(default_factory=list)

    def summary_stats(self) -> Dict[str, int]:
        return {
            "slide_count": len(self.slides),
            "image_count": sum(len(s.images) for s in self.slides),
            "notes_count": sum(1 for s in self.slides if s.speaker_notes.strip()),
        }


class SlideExtractor(Protocol):
    """Protocol for deck extractors."""

    def extract(self, source_path: Path, media_dir: Optional[Path] = None) -> ExtractedDeck:
        ...


class OpenXMLPptxExtractor:
    """Extracts slide text, speaker notes, and embedded media from .pptx via raw OpenXML."""

    @staticmethod
    def _slide_sort_key(entry_name: str) -> int:
        stem = Path(entry_name).stem.replace("slide", "")
        return int(stem) if stem.isdigit() else 99999

    @staticmethod
    def _clean_text(text: str) -> str:
        return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", text).strip()

    def extract(self, source_path: Path, media_dir: Optional[Path] = None) -> ExtractedDeck:
        source_path = Path(source_path)
        if media_dir is not None:
            media_dir = Path(media_dir)
            media_dir.mkdir(parents=True, exist_ok=True)

        deck = ExtractedDeck(source_file=source_path.name, title=source_path.stem)
        ns = OPENXML_NAMESPACES

        with zipfile.ZipFile(source_path, "r") as archive:
            all_files = set(archive.namelist())
            slide_files = sorted(
                (f for f in all_files if f.startswith("ppt/slides/slide") and f.endswith(".xml")),
                key=self._slide_sort_key,
            )

            for idx, slide_path in enumerate(slide_files, start=1):
                slide_root = ET.fromstring(archive.read(slide_path))
                paragraphs: List[str] = []
                for p_elem in slide_root.iter(f"{{{ns['a']}}}p"):
                    runs = [t.text for t in p_elem.iter(f"{{{ns['a']}}}t") if t.text]
                    text = self._clean_text("".join(runs))
                    if text and text not in paragraphs:
                        paragraphs.append(text)

                title = paragraphs[0] if paragraphs else f"Slide {idx}"
                body = paragraphs[1:] if len(paragraphs) > 1 else []
                slide_images: List[str] = []
                notes_text = ""

                rels_path = f"ppt/slides/_rels/{Path(slide_path).name}.rels"
                if rels_path in all_files:
                    rels_root = ET.fromstring(archive.read(rels_path))
                    for rel in rels_root.iter(f"{{{ns['pr']}}}Relationship"):
                        r_type = rel.attrib.get("Type", "")
                        target = rel.attrib.get("Target", "").replace("../", "ppt/")
                        if "image" in r_type and media_dir is not None and target in all_files:
                            out_name = f"{source_path.stem[:12].replace(' ', '_')}_s{idx}_{Path(target).name}"
                            out_path = media_dir / out_name
                            out_path.write_bytes(archive.read(target))
                            slide_images.append(out_name)
                        elif "notesSlide" in r_type and target in all_files:
                            notes_root = ET.fromstring(archive.read(target))
                            note_lines = []
                            for p_elem in notes_root.iter(f"{{{ns['a']}}}p"):
                                p_text = "".join(
                                    t.text for t in p_elem.iter(f"{{{ns['a']}}}t") if t.text
                                ).strip()
                                if p_text and not p_text.isdigit():
                                    note_lines.append(p_text)
                            notes_text = "\n".join(note_lines)

                deck.slides.append(
                    ExtractedSlide(
                        slide_number=idx,
                        title=title,
                        paragraphs=body,
                        speaker_notes=notes_text,
                        images=slide_images,
                    )
                )

        return deck


def export_deck_json(decks: List[ExtractedDeck], output_json: Path) -> Path:
    """Serializes extracted decks into a clean JSON inventory."""
    payload = [
        {
            "source_file": d.source_file,
            "title": d.title,
            "stats": d.summary_stats(),
            "slides": [
                {
                    "slide_number": s.slide_number,
                    "title": s.title,
                    "paragraphs": s.paragraphs,
                    "speaker_notes": s.speaker_notes,
                    "images": s.images,
                }
                for s in d.slides
            ],
        }
        for d in decks
    ]
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_json
