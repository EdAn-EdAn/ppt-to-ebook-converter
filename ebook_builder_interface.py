"""
ebook_builder_interface.py
Sanitized public interface for Stage 3: Publication-Grade Academic DOCX Assembly.
Defines typography, color tokens, shaded pedagogical callout boxes, PIL-gated
figure insertion, and modular chapter assembly contracts.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Protocol, Tuple
from PIL import Image


@dataclass(frozen=True)
class CalloutVariant:
    """Visual specification for a 1-cell shaded pedagogical callout box."""

    key: str
    bg_hex: str
    border_hex: str
    title_rgb: Tuple[int, int, int]
    prefix: str


CALLOUT_VARIANTS: Dict[str, CalloutVariant] = {
    "concept": CalloutVariant("concept", "F0F4F8", "1B365D", (0x1B, 0x36, 0x5D), "CORE CONCEPT: "),
    "clinical": CalloutVariant("clinical", "FFF9E6", "C05621", (0xC0, 0x56, 0x21), "CLINICAL NOTE: "),
    "faculty": CalloutVariant("faculty", "F6F0F8", "5B2C6F", (0x5B, 0x2C, 0x6F), "FACULTY INSIGHT: "),
    "practice": CalloutVariant("practice", "EDF7ED", "276749", (0x27, 0x67, 0x49), "CONSTRUCTIVE BLUEPRINT: "),
}


@dataclass(frozen=True)
class BookMetadata:
    """Metadata used for cover page, front matter, and running headers/footers."""

    title: str
    subtitle: str
    author: str
    department: str
    institution: str
    font_family: str = "Georgia"
    figure_width_inches: float = 5.4
    min_figure_px: Tuple[int, int] = (120, 80)


@dataclass
class ChapterSpec:
    """Modular chapter payload passed to the DOCX assembler."""

    chapter_number: int
    title: str
    subtitle: str
    learning_objectives: List[str] = field(default_factory=list)
    sections: List[Dict[str, str]] = field(default_factory=list)
    summary_points: List[str] = field(default_factory=list)
    review_questions: List[str] = field(default_factory=list)


def validate_figure_asset(
    image_path: Path,
    min_width: int = 120,
    min_height: int = 80,
) -> Optional[Tuple[int, int]]:
    """
    Filters out tiny decorative icons or unsupported formats before DOCX embedding.
    Returns (width, height) if valid, else None.
    """
    if not image_path.exists():
        return None
    try:
        with Image.open(image_path) as img:
            if img.format not in {"PNG", "JPEG", "JPG", "WEBP"}:
                return None
            w, h = img.size
            if w < min_width or h < min_height:
                return None
            return (w, h)
    except Exception:
        return None


class AcademicDocxBuilder(Protocol):
    """Protocol for modular textbook DOCX builders."""

    def configure_styles(self, meta: BookMetadata) -> None:
        ...

    def add_cover_and_front_matter(self, meta: BookMetadata) -> None:
        ...

    def add_chapter(self, chapter: ChapterSpec, media_dir: Path) -> None:
        ...

    def add_callout(self, variant: str, title: str, paragraphs: List[str]) -> None:
        ...

    def save(self, output_path: Path) -> Path:
        ...
