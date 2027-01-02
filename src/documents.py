"""Bounded document ingestion and editable mission exports.

Inputs: Uploaded bytes or saved mission text. Outputs: text, DOCX and PPTX bytes.
Assumptions: Local trusted user; document text is untrusted reference data.
No macros, links, or embedded files are executed or fetched. Author: Carter Tan.
"""

import io
import re
import textwrap
import zipfile
import json
import sys
import unicodedata
from pathlib import Path
from typing import Any

MAX_UPLOAD = 10 * 1024 * 1024
MAX_TEXT = 120_000
EXTENSIONS = {".txt", ".md", ".pdf", ".docx", ".pptx"}


def word_block_text(container: Any, depth: int = 0) -> str:
    """Read paragraphs and nested tables in order with an explicit nesting bound."""
    if depth > 32:
        raise ValueError("Word table nesting exceeds the supported limit. Flatten deeply nested tables first.")
    parts = []
    for block in container.iter_inner_content():
        if hasattr(block, "text"):
            parts.append(block.text)
        else:
            rows, seen = [], set()
            for row in block.rows:
                cells = []
                for cell in row.cells:
                    # Merged grid positions reference the same cell; do not amplify nested text.
                    if cell._tc not in seen:
                        seen.add(cell._tc)
                        cells.append(word_block_text(cell, depth + 1))
                if cells:
                    rows.append(" | ".join(cells))
            parts.append("\n".join(rows))
    return "\n".join(parts)


def extract_text(data: bytes, filename: str) -> str:
    """Extract visible text with explicit size limits; reject empty scans."""
    suffix = Path(filename).suffix.lower()
    if suffix not in EXTENSIONS or not data or len(data) > MAX_UPLOAD:
        raise ValueError("Choose a nonempty TXT, MD, PDF, DOCX or PPTX file up to 10 MB.")
    try:
        if suffix in {".docx", ".pptx"}:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                members = archive.infolist()
                # ZIP permits duplicate names; Office readers may select different versions.
                if len({member.filename for member in members}) != len(members):
                    raise ValueError("Office document contains duplicate package parts. Resave it as a clean Office file.")
                if len(members) > 2000 or sum(m.file_size for m in members) > 40 * 1024 * 1024:
                    raise ValueError("Office document is too large after decompression.")
                if any("vbaproject" in m.filename.lower() for m in members):
                    raise ValueError("Macro content is not supported.")
        if suffix in {".txt", ".md"}:
            text = data.decode("utf-8-sig")
        elif suffix == ".docx":
            from docx import Document
            document = Document(io.BytesIO(data))
            text = word_block_text(document)
        elif suffix == ".pptx":
            from pptx import Presentation
            deck = Presentation(io.BytesIO(data))
            from pptx.enum.shapes import MSO_SHAPE_TYPE
            pages = []
            for index, slide in enumerate(deck.slides):
                parts = []
                # Traverse groups iteratively: retain drawing order without recursion limits.
                pending = list(reversed(list(slide.shapes)))
                while pending:
                    shape = pending.pop()
                    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                        pending.extend(reversed(list(shape.shapes)))
                    elif shape.has_text_frame:
                        parts.append(shape.text)
                    elif shape.has_table:
                        parts.append("\n".join(" | ".join(cell.text for cell in row.cells)
                                               for row in shape.table.rows))
                pages.append(f"Slide {index + 1}\n" + "\n".join(parts))
            text = "\n\n".join(pages)
        else:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(data)) as document:
                if len(document.pages) > 200:
                    raise ValueError("PDFs are limited to 200 pages.")
                pages = [page.extract_text() or "" for page in document.pages]
                text = "\n\n".join(f"Page {i + 1}\n{page}" for i, page in enumerate(pages))
                if not any(page.strip() for page in pages):
                    raise ValueError("No readable text. Scanned documents need OCR first.")
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text).strip()
        if not text or len(text) > MAX_TEXT:
            raise ValueError("Extracted text must contain 1–120,000 characters. Split large documents first.")
        return text
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Cannot read this document. Check its format, encoding and password protection.") from exc


def chunks(text: str, size: int = 2600) -> list[str]:
    """Split without dropping text; prefer paragraph boundaries."""
    result = []
    while text:
        cut = len(text) if len(text) <= size else text.rfind("\n", 0, size)
        if cut < size // 2 and len(text) > size:
            cut = size
        result.append(text[:cut].strip())
        text = text[cut:].strip()
    return [part for part in result if part]


def response_slide_lines(text: str) -> list[str]:
    """Count likely visual wraps before paginating the standard 20-point response."""
    lines = []
    for line in text.splitlines():
        for part in textwrap.wrap(line, width=72, replace_whitespace=False) or [""]:
            # The 12-inch box has about 42 em after margins. Reserve two for
            # font substitution and count wide Latin letters as well as CJK.
            width = sum(1.0 if char in "WMwm@%" or unicodedata.east_asian_width(char) in "WF"
                        else 0.8 if char.isupper() else 0.3 if char in " il.,:" else 0.55
                        for char in part)
            if width > 40:
                lines.extend(textwrap.wrap(part, width=40, replace_whitespace=False))
            else:
                lines.append(part)
    return lines


def export_mission(mission: dict, format_name: str) -> bytes:
    """Export the final completed response; preserve wording and provenance."""
    if mission.get("status") != "completed" or not mission.get("steps"):
        raise ValueError("Exports require a completed mission.")
    step = mission["steps"][-1]
    text = step.get("output", "").strip()
    if not text:
        raise ValueError("This mission has no final response to export.")
    provenance = f"{step['name']} · {step['model']} · {mission['created']}"
    title = re.sub(r"[^\w\s]", "", mission["prompt"].splitlines()[0])[:80].strip() or "Mission response"
    output = io.BytesIO()
    if format_name == "docx":
        from docx import Document
        from docx.shared import Pt, RGBColor
        doc = Document()
        doc.core_properties.author = "My Bulter Enterprise"
        doc.core_properties.title = title
        # Remove template decoration so generated report titles remain plain black.
        for border in doc.styles.element.xpath(".//w:pBdr"):
            border.getparent().remove(border)
        for name in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3"):
            doc.styles[name].font.name = "Calibri"
            doc.styles[name].font.color.rgb = RGBColor(0, 0, 0)
        doc.styles["Normal"].font.size = Pt(11)
        doc.add_heading(title, 0)
        doc.add_paragraph(provenance)
        doc.add_heading("Request", 1)
        doc.add_paragraph(mission["prompt"])
        doc.add_heading("Response", 1)
        fence = ""
        for line in text.splitlines():
            # Keep code literal. Turning a shell or Python comment into a heading
            # removes its leading hash and changes the text copied from Word.
            marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if fence:
                if marker and marker[1].startswith(fence) and not marker[2].strip():
                    fence = ""
                doc.add_paragraph(line)
                continue
            if marker and (marker[1][0] == "~" or "`" not in marker[2]):
                fence = marker[1]
            heading = re.match(r"^(#{1,3})\s+(.+)", line)
            if heading:
                doc.add_heading(heading[2], len(heading[1]))
            else:
                doc.add_paragraph(line)
        doc.save(output)
    elif format_name == "pptx":
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.dml.color import RGBColor
        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        footer = provenance
        notes = "Original request: " + mission["prompt"]
        # The 10-point footer has about 84 em. Never cut off an identifier or date.
        if len(footer) > 80 or len(footer.splitlines()) > 1 or "\t" in footer:
            footer = f"Bulter and model in speaker notes · {mission['created']}"
            notes = f"Bulter: {step['name']}\nModel: {step['model']}\n\n{notes}"
        lines = response_slide_lines(text)
        pages = [lines[i:i + 14] for i in range(0, len(lines), 14)]
        for index, page in enumerate(pages):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = RGBColor.from_string("191817")
            for x, y, w, h, content, size, color in (
                (.65, .4, 12, .6, f"Mission response  {index + 1} / {len(pages)}", 28, "D7B780"),
                (.65, 1.25, 12, 5.5, "\n".join(page), 20, "F1ECE3"),
                (.65, 7, 12, .3, footer, 10, "D7B780"),
            ):
                frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
                frame.word_wrap = True
                frame.text = content
                for paragraph in frame.paragraphs:
                    paragraph.font.size = Pt(size)
                    paragraph.font.color.rgb = RGBColor.from_string(color)
            slide.notes_slide.notes_text_frame.text = notes
        deck.save(output)
    else:
        raise ValueError("Choose docx or pptx.")
    return output.getvalue()


if __name__ == "__main__":
    # Extraction runs in a short-lived child so a malformed parser input can time out.
    try:
        import resource
        # macOS does not reliably support RLIMIT_AS; compressed inputs have a separate cap.
        if sys.platform != "darwin":
            resource.setrlimit(resource.RLIMIT_AS, (1024 ** 3, 1024 ** 3))
        resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
        result = {"text": extract_text(sys.stdin.buffer.read(MAX_UPLOAD + 1), sys.argv[1])}
    except Exception as error:
        result = {"error": str(error) if isinstance(error, ValueError) else "Document extraction failed."}
    sys.stdout.write(json.dumps(result))
