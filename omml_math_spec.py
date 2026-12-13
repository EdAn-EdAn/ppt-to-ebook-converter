"""
omml_math_spec.py
Sanitized specification and converter for Stage 2/3: LaTeX -> MathML -> Native Word OMML.
Prevents raw ASCII math or '$...$' strings from appearing in generated .docx textbooks.
"""

import re
from typing import List, Optional, Tuple


OMML_NAMESPACE = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MATH_TOKEN_PATTERN = re.compile(r"(\$\$.*?\$\$|\$.*?\$)", re.DOTALL)


def strip_math_delimiters(latex_str: str) -> Tuple[str, bool]:
    """
    Strips '$...$' or '$$...$$' delimiters and returns (clean_latex, is_display_math).
    """
    clean = latex_str.strip()
    if clean.startswith("$$") and clean.endswith("$$") and len(clean) >= 4:
        return clean[2:-2].strip(), True
    if clean.startswith("$") and clean.endswith("$") and len(clean) >= 2:
        return clean[1:-1].strip(), False
    return clean, False


def patch_omml_xml(omml_xml: str) -> str:
    """
    Applies two critical OpenXML fixes required by Microsoft Word:
    1. Fixes malformed '</m:groupChr>' closing tag emitted by mathml2omml for \\vec / \\bar
       inside <m:groupChrPr> blocks.
    2. Ensures the mandatory Word OMML namespace is declared on <m:oMath>.
    """
    patched = re.sub(
        r"(<m:groupChrPr>[\s\S]*?)</m:groupChr>",
        r"\1</m:groupChrPr>",
        omml_xml,
    )
    if "xmlns:m=" not in patched:
        patched = patched.replace(
            "<m:oMath>",
            f'<m:oMath xmlns:m="{OMML_NAMESPACE}">',
        )
    return patched


def latex_to_omml_xml(latex_str: str) -> Optional[str]:
    """
    Converts a LaTeX expression into a Word-compatible <m:oMath> XML string.
    Requires 'latex2mathml' and 'mathml2omml' at runtime.
    """
    from latex2mathml.converter import convert as latex2mathml
    import mathml2omml

    clean_latex, _ = strip_math_delimiters(latex_str)
    if not clean_latex:
        return None
    mml = latex2mathml(clean_latex)
    omml = mathml2omml.convert(mml)
    return patch_omml_xml(omml)


def tokenize_rich_text(text: str) -> List[Tuple[str, str]]:
    """
    Splits mixed prose and LaTeX into typed tokens: ('text' | 'inline_math' | 'display_math', content).
    """
    tokens: List[Tuple[str, str]] = []
    for part in MATH_TOKEN_PATTERN.split(text):
        if not part:
            continue
        if part.startswith("$$") and part.endswith("$$"):
            tokens.append(("display_math", part))
        elif part.startswith("$") and part.endswith("$"):
            tokens.append(("inline_math", part))
        else:
            tokens.append(("text", part))
    return tokens
