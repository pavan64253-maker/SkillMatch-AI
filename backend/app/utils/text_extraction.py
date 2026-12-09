"""Document text extraction (PyMuPDF for PDF, python-docx for DOCX) and structured parsing."""

import io
import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import docx
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

EDUCATION_KEYWORDS = [
    "b.tech", "b.e.", "b.sc", "b.s.", "bachelor", "m.tech", "m.s.", "m.sc",
    "master", "mba", "ph.d", "phd", "doctorate", "associate degree", "diploma",
    "university", "institute of technology", "college", "computer science",
    "data science", "information technology", "software engineering",
]

HEADER_STOP_WORDS = {
    "resume", "curriculum vitae", "cv", "profile", "summary", "contact",
    "experience", "education", "skills", "projects", "objective",
}


def extract_text_from_pdf_bytes(content: bytes) -> str:
    """Extract readable text from PDF bytes using PyMuPDF."""
    try:
        pages_text: List[str] = []
        with fitz.open(stream=content, filetype="pdf") as doc:
            for page in doc:
                text = page.get_text("text")
                if text:
                    pages_text.append(text)
        extracted = "\n".join(pages_text).strip()
        if not extracted:
            raise ValueError("No selectable text found in PDF (scanned image PDFs are not supported).")
        return extracted
    except ValueError:
        raise
    except Exception as exc:
        logger.exception("Failed to parse PDF document: %s", exc)
        raise ValueError(f"Could not extract text from PDF: {exc}") from exc


def extract_text_from_docx_bytes(content: bytes) -> str:
    """Extract readable text from DOCX bytes (paragraphs and tables) using python-docx."""
    try:
        document = docx.Document(io.BytesIO(content))
        parts: List[str] = []
        for para in document.paragraphs:
            if para.text and para.text.strip():
                parts.append(para.text.strip())
        for table in document.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text and cell.text.strip()]
                if row_cells:
                    parts.append(" | ".join(row_cells))
        extracted = "\n".join(parts).strip()
        if not extracted:
            raise ValueError("The DOCX file contains no readable text.")
        return extracted
    except ValueError:
        raise
    except Exception as exc:
        logger.exception("Failed to parse DOCX document: %s", exc)
        raise ValueError(f"Could not extract text from DOCX: {exc}") from exc


def extract_resume_text(ext: str, content: bytes) -> str:
    """Dispatch document text extraction based on validated extension."""
    if ext == ".pdf":
        return extract_text_from_pdf_bytes(content)
    if ext == ".docx":
        return extract_text_from_docx_bytes(content)
    raise ValueError(f"Unsupported extension for extraction: {ext}")


def extract_candidate_name(text: str) -> Optional[str]:
    """Heuristically extract the candidate's name from the top lines of a resume."""
    role_words = {
        "engineer", "developer", "scientist", "analyst", "manager",
        "architect", "consultant", "specialist", "intern", "lead", "director",
    }
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        lower = line.lower()
        if any(tok in lower for tok in ("@", "http", "linkedin", "github", "+")):
            continue
        if re.search(r"\b(phone|tel|mobile|email)\b", lower):
            continue
        if any(char.isdigit() for char in line):
            continue
        if lower.strip(":- ") in HEADER_STOP_WORDS:
            continue
        words = [w for w in re.split(r"\s+", line) if w]
        if any(w.lower() in role_words for w in words):
            continue
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'-]+$", w) for w in words):
            return " ".join(words)
    return None


def extract_education(text: str) -> List[str]:
    """Extract lines mentioning degrees or academic institutions."""
    found: List[str] = []
    seen = set()
    for raw_line in text.splitlines():
        line = " ".join(raw_line.strip().split())
        if len(line) < 6 or len(line) > 180:
            continue
        lower = line.lower()
        if any(kw in lower for kw in EDUCATION_KEYWORDS):
            if lower not in seen:
                seen.add(lower)
                found.append(line)
        if len(found) >= 6:
            break
    return found


def extract_experience_info(text: str) -> Dict[str, Any]:
    """Extract estimated years of experience and relevant experience snippets."""
    lower = text.lower()
    explicit_matches = re.findall(
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp|in\s+[a-z])",
        lower,
    )
    years_candidates: List[float] = [float(val) for val in explicit_matches if float(val) <= 45]

    # Also detect generic "X+ years" mentions
    if not years_candidates:
        generic = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", lower)
        years_candidates = [float(val) for val in generic if 0.5 <= float(val) <= 45]

    # Estimate from employment year ranges like 2019 - 2023 or 2021 - Present
    current_year = datetime.now().year
    ranges = re.findall(r"\b(19\d{2}|20[0-2]\d)\s*[-–to]+\s*(present|current|now|19\d{2}|20[0-2]\d)\b", lower)
    range_total = 0.0
    for start_str, end_str in ranges:
        start_y = int(start_str)
        end_y = current_year if end_str in {"present", "current", "now"} else int(end_str)
        if 1985 <= start_y <= end_y <= current_year + 1:
            span = end_y - start_y
            if 0 < span <= 30:
                range_total += span

    estimated_years: Optional[float] = None
    if years_candidates:
        estimated_years = round(max(years_candidates), 1)
    elif range_total > 0:
        estimated_years = round(min(range_total, 40.0), 1)

    highlights: List[str] = []
    role_keywords = (
        "engineer", "developer", "scientist", "analyst", "manager",
        "architect", "intern", "consultant", "lead", "specialist",
    )
    for raw_line in text.splitlines():
        line = " ".join(raw_line.strip().split())
        if 10 <= len(line) <= 160 and any(kw in line.lower() for kw in role_keywords):
            if line not in highlights:
                highlights.append(line)
        if len(highlights) >= 6:
            break

    return {
        "estimated_years": estimated_years,
        "highlights": highlights,
        "date_ranges_detected": len(ranges),
    }
