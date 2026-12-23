"""Mission attachment parsing and source-preserving Office template output.

Inputs: Bounded uploaded bytes and completed mission output. Outputs: safe previews
and editable Office bytes. Assumptions: Files are untrusted, never executable;
Office templates use explicit {{RESPONSE}} placeholders. Author: Carter Tan.
"""
import base64
import io
import json
import ipaddress
import re
import sys
import warnings
import zipfile
from bisect import bisect_right
from collections.abc import Iterator
from copy import deepcopy
from itertools import accumulate, groupby
from pathlib import Path
from urllib.parse import unquote, urlsplit
from lxml import etree as ET

from PIL import Image, ImageOps
from src.documents import MAX_UPLOAD, extract_text

IMAGE_TYPES = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
MAX_REFERENCE = 12000


def citation_target_allowed(target: str) -> bool:
    """Accept bounded HTTPS citation syntax without resolving or fetching URLs.

    Only DNS names and default HTTPS ports are allowed. This validates syntax,
    not the publisher's trustworthiness, DNS resolution or citation accuracy.
    """
    if (not target or len(target) > 2048 or "\\" in target
            or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in target)
            or re.search(r"%(?![0-9a-fA-F]{2})", target)
            or any(ord(char) < 32 or ord(char) == 127 for char in unquote(target))):
        return False
    try:
        url = urlsplit(target)
        host = url.hostname or ""
        if (url.scheme != "https" or url.username is not None or url.password is not None
                or url.port not in (None, 443) or not host or host.endswith(".")):
            return False
        try:
            ipaddress.ip_address(host)
        except ValueError:
            pass
        else:
            return False
        # Reject intranet names and malformed authorities; no DNS lookup occurs.
        labels = host.split(".")
        return (len(host) <= 253 and len(labels) >= 2
                and labels[-1] not in {"localhost", "local", "internal", "invalid", "test"}
                and not labels[-1].isdigit()
                and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                        for label in labels))
    except ValueError:
        return False


def validate_office_part(name: str, content: bytes) -> None:
    """Reject active package parts and allow only validated external hyperlinks."""
    lowered = name.lower()
    if "/embeddings/" in lowered or "/activex/" in lowered:
        raise ValueError("Remove embedded objects or active content from this Office file.")
    if not lowered.endswith(".rels"):
        return
    namespace = "http://schemas.openxmlformats.org/package/2006/relationships"
    hyperlink_types = {"http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                       "http://purl.oclc.org/ooxml/officeDocument/relationships/hyperlink"}
    try:
        root = ET.fromstring(content, parser=ET.XMLParser(resolve_entities=False, no_network=True))
        if root.tag != f"{{{namespace}}}Relationships" or root.getroottree().docinfo.doctype:
            raise ValueError("Invalid Office relationships.")
        identifiers = set()
        for node in root:
            identifier, target = node.get("Id"), node.get("Target", "")
            if (node.tag != f"{{{namespace}}}Relationship" or not identifier or identifier in identifiers
                    or not target or not node.get("Type")):
                raise ValueError("Invalid Office relationships.")
            identifiers.add(identifier)
            mode = node.get("TargetMode", "Internal")
            if mode == "External":
                if node.get("Type") not in hyperlink_types or not citation_target_allowed(target):
                    raise ValueError("Only validated HTTPS citation hyperlinks may be external Office relationships.")
            elif mode != "Internal" or "\\" in target or urlsplit(target).scheme or target.startswith("//"):
                raise ValueError("Invalid internal Office relationship target or mode.")
    except ET.XMLSyntaxError as exc:
        raise ValueError("Invalid Office relationships XML.") from exc


def parse(data: bytes, filename: str) -> dict:
    """Decode actual content; strip image metadata and bound decoded dimensions."""
    if not data or len(data) > MAX_UPLOAD:
        raise ValueError("Choose a nonempty file up to 10 MB.")
    suffix = Path(filename).suffix.lower()
    if suffix in IMAGE_TYPES:
        Image.MAX_IMAGE_PIXELS = 20_000_000
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as source:
                if source.format != IMAGE_TYPES[suffix] or source.width * source.height > 20_000_000:
                    raise ValueError("Image format mismatch or image exceeds 20 megapixels.")
                if getattr(source, "n_frames", 1) != 1:
                    raise ValueError("Upload a single still image.")
                image = ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail((1600, 1600))
                output = io.BytesIO()
                image.save(output, format="JPEG", quality=90)
                return {"kind": "image", "text": "", "image": base64.b64encode(output.getvalue()).decode(),
                        "width": image.width, "height": image.height}
    text = extract_text(data, filename)
    if len(text) > MAX_REFERENCE:
        raise ValueError("Extracted text exceeds 12,000 characters. Split the document into smaller files; nothing was truncated.")
    return {"kind": "document", "text": text}


def _paragraph_runs(root: ET._Element, ns: str, *, placeholders: bool = False,
                    preserve_spacing: bool = False) -> Iterator[list[ET._Element]]:
    """Visit each text node once, splitting at nested text box paragraphs."""
    paragraph, text = f"{{{ns}}}p", f"{{{ns}}}t"
    # Formatting runs may split a marker, but a visible break or tab ends it.
    # Keep paragraph grouping unchanged for exact edits and stored review hashes.
    separators = tuple(f"{{{ns}}}{tag}" for tag in ("br", "cr", "tab")) if placeholders or preserve_spacing else ()
    depth = 0
    nodes = []
    for event, node in ET.iterwalk(root, events=("start", "end"), tag=(paragraph, text, *separators)):
        if preserve_spacing and node.tag in separators:
            # Word tab stops also use w:tab, but only run tabs are visible.
            if depth and event == "start" and node.getparent().tag in (paragraph, f"{{{ns}}}r"):
                nodes.append(node)
            continue
        if node.tag == paragraph or node.tag in separators:
            # Neither side of a nested paragraph can share a marker with its content.
            if nodes:
                yield nodes
                nodes = []
            if node.tag == paragraph:
                depth += 1 if event == "start" else -1
        elif depth and event == "start":
            nodes.append(node)


def _word_spacing(node: ET._Element, ns: str) -> None:
    """Encode line breaks and tabs as Word run elements without changing run styling."""
    parts = re.split(r"(\r\n|[\r\n\t])", node.text or "")
    if len(parts) == 1:
        return
    node.text = parts[0]
    cursor = node
    for index in range(1, len(parts), 2):
        kind = "tab" if parts[index] == "\t" else "br"
        separator = ET.Element(f"{{{ns}}}{kind}")
        cursor.addnext(separator)
        cursor = separator
        if parts[index + 1]:
            segment = ET.Element(node.tag, attrib=dict(node.attrib))
            segment.text = parts[index + 1]
            cursor.addnext(segment)
            cursor = segment


def _slide_spacing(node: ET._Element, ns: str, remaining: int) -> int:
    """Encode PowerPoint soft breaks as siblings of the styled text run."""
    run = node.getparent()
    lines = re.split(r"\r\n|[\r\n]", node.text or "")
    if len(lines) == 1 or run.tag != f"{{{ns}}}r":
        return remaining
    style = run.find(f"{{{ns}}}rPr")
    # Bound repeated style copies across all slides in an untrusted template.
    style_size = len(ET.tostring(style)) if style is not None else 0
    remaining -= (len(lines) - 1) * (64 + style_size)
    if remaining < 0:
        raise ValueError("PowerPoint line formatting is too large. Shorten the response or simplify the template.")
    node.text = lines[0]
    cursor = run
    for line in lines[1:]:
        br = ET.Element(f"{{{ns}}}br")
        cursor.addnext(br)
        cursor = br
        if line:
            segment = ET.Element(run.tag)
            if style is not None:
                segment.append(deepcopy(style))
            ET.SubElement(segment, node.tag, attrib=dict(node.attrib)).text = line
            cursor.addnext(segment)
            cursor = segment
    return remaining


def template_output(data: bytes, filename: str, mission: dict) -> bytes:
    """Replace explicit markers, including split runs, while retaining Office parts."""
    if mission.get("status") != "completed":
        raise ValueError("Complete the mission before exporting a template.")
    suffix = Path(filename).suffix.lower()
    if suffix not in {".docx", ".pptx"}:
        raise ValueError("Templates must be DOCX or PPTX files.")
    extract_text(data, filename)  # Repeat ZIP and macro limits before opening the package.
    replacements = {"{{RESPONSE}}": mission["steps"][-1]["output"], "{{REQUEST}}": mission["prompt"]}
    output = io.BytesIO()
    count = 0
    spacing_budget = MAX_UPLOAD
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as destination:
        for item in source.infolist():
            content = source.read(item.filename)
            validate_office_part(item.filename, content)
            eligible = item.filename == "word/document.xml" or (item.filename.startswith("ppt/slides/slide") and item.filename.endswith(".xml"))
            if eligible:
                root = ET.fromstring(content, parser=ET.XMLParser(resolve_entities=False, no_network=True))
                ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main" if suffix == ".docx" else "http://schemas.openxmlformats.org/drawingml/2006/main"
                changed = False
                for nodes in _paragraph_runs(root, ns, placeholders=True):
                    runs = [node.text or "" for node in nodes]
                    matches = list(re.finditer(r"\{\{(?:RESPONSE|REQUEST)\}\}", "".join(runs)))
                    if not matches:
                        continue
                    changed = True
                    offsets = list(accumulate(map(len, runs), initial=0))
                    # Work backwards so offsets stay valid and inserted text is never reinterpreted.
                    for match in reversed(matches):
                        key = match.group()
                        count += int(key == "{{RESPONSE}}")
                        first = bisect_right(offsets, match.start()) - 1
                        last = bisect_right(offsets, match.end() - 1) - 1
                        for index in range(first, last + 1):
                            node = nodes[index]
                            value = node.text or ""
                            prefix = value[:match.start() - offsets[index]] if index == first else ""
                            suffix_text = value[match.end() - offsets[index]:] if index == last else ""
                            node.text = prefix + (replacements[key] if index == first else "") + suffix_text
                            node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                    # Split only after all replacements so original offsets remain valid.
                    for node, original in zip(nodes, runs):
                        if node.text == original:
                            continue
                        if suffix == ".docx":
                            _word_spacing(node, ns)
                        else:
                            spacing_budget = _slide_spacing(node, ns, spacing_budget)
                if changed:
                    content = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            destination.writestr(item, content)
    if not count:
        raise ValueError("Add {{RESPONSE}} to a paragraph or slide text box without a line break or tab inside the marker.")
    return output.getvalue()


def main() -> None:
    """Run parsing in a time-limited worker; never return parser exception details."""
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    try:
        result = parse(sys.stdin.buffer.read(MAX_UPLOAD + 1), sys.argv[1])
    except ValueError as exc:
        result = {"error": str(exc)}
    except Exception:
        result = {"error": "Cannot decode this file. Upload a valid supported document or still photo."}
    sys.stdout.write(json.dumps(result))


def _ordered_slide_parts(data: bytes, include_notes: bool) -> list[str]:
    """Read original part names before python-pptx renumbers slides on collection access."""
    from pptx import Presentation
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT

    deck = Presentation(io.BytesIO(data))
    names = []
    try:
        for entry in deck._element.sldIdLst:
            slide = deck.part.related_part(entry.rId)
            names.append(str(slide.partname).lstrip("/"))
            if include_notes:
                for rel in slide.rels.values():
                    if rel.reltype == RT.NOTES_SLIDE:
                        names.append(str(rel.target_part.partname).lstrip("/"))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError("Cannot establish PowerPoint slide and speaker note order.") from exc
    return names


def _review_text(nodes: list[ET._Element], ns: str) -> str:
    """Represent visible line breaks and tabs without changing editable targets."""
    spacing = {f"{{{ns}}}br": "\n", f"{{{ns}}}cr": "\n", f"{{{ns}}}tab": "\t"}
    return "".join(spacing.get(node.tag, node.text or "") for node in nodes)


def office_paragraphs(data: bytes, filename: str, *, include_notes: bool = False,
                      presentation_order: bool = False, legacy_word: bool = False,
                      preserve_spacing: bool = False) -> list[str]:
    """Extract editable text, optionally including speaker bodies for artifact review."""
    extract_text(data, filename)
    paragraphs = []
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        names = source.namelist()
        for name in names:
            validate_office_part(name, source.read(name))
        if presentation_order and Path(filename).suffix.lower() == ".pptx":
            ordered = _ordered_slide_parts(data, include_notes)
            # Never silently drop unreferenced material from an edit or its review.
            expected = {name for name in names if name.endswith(".xml") and (
                name.startswith("ppt/slides/slide") or (include_notes and name.startswith("ppt/notesSlides/notesSlide")))}
            if set(ordered) != expected or len(ordered) != len(expected):
                raise ValueError("PowerPoint slide or speaker note relationships are incomplete or ambiguous.")
            names = ordered
        for name in names:
            if name == "word/document.xml" or (name.startswith("ppt/slides/slide") and name.endswith(".xml")):
                root = ET.fromstring(source.read(name), parser=ET.XMLParser(resolve_entities=False, no_network=True))
                ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main" if name.startswith("word/") else "http://schemas.openxmlformats.org/drawingml/2006/main"
                groups = _paragraph_runs(root, ns, preserve_spacing=preserve_spacing)
                if legacy_word and name == "word/document.xml":
                    # Older reviews counted text box content in the anchor as well.
                    groups = (list(p.iter(f"{{{ns}}}t")) for p in root.iter(f"{{{ns}}}p"))
                for nodes in groups:
                    text = _review_text(nodes, ns)
                    if text.strip():
                        paragraphs.append(text)
            elif include_notes and name.startswith("ppt/notesSlides/notesSlide") and name.endswith(".xml"):
                root = ET.fromstring(source.read(name), parser=ET.XMLParser(resolve_entities=False, no_network=True))
                namespaces = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
                              "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
                for shape in root.findall(".//p:sp", namespaces):
                    # Only speaker bodies are substantive; skip slide numbers and master furniture.
                    if shape.find("p:nvSpPr/p:nvPr/p:ph[@type='body']", namespaces) is None:
                        continue
                    if preserve_spacing:
                        groups = _paragraph_runs(shape, namespaces["a"], preserve_spacing=True)
                    else:
                        groups = (p.findall(".//a:t", namespaces) for p in shape.findall(".//a:p", namespaces))
                    for nodes in groups:
                        text = _review_text(nodes, namespaces["a"])
                        if text.strip():
                            paragraphs.append("Speaker notes: " + text)
    return paragraphs


def _citation_group(node: ET._Element) -> ET._Element | str | None:
    """Keep styled runs together while distinguishing adjacent link targets."""
    wrapper = next(node.iterancestors("{*}hyperlink"), None)
    if wrapper is not None:
        return wrapper
    link = node.getparent().find(".//{*}hlinkClick")
    if link is None:
        return None
    return link.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") or link


def _linked_text(node: ET._Element) -> bool:
    return _citation_group(node) is not None


def _citation_positions(text: str, labels: list[str]) -> list[int] | None:
    """Return positions only when the ordered labels have one non-overlapping match."""
    positions = []
    cursor = 0
    for label in labels:
        position = text.find(label, cursor)
        if position < 0:
            return None
        positions.append(position)
        cursor = position + len(label)
    # Earliest and latest placements must agree, including for repeated link text.
    end = len(text)
    for label, position in zip(reversed(labels), reversed(positions)):
        if text.rfind(label, 0, end) != position:
            return None
        end = position
    return positions


def _add_citation_prose(first_node: ET._Element, last_node: ET._Element, before: str, after: str,
                        gaps: list[tuple[ET._Element, str]]) -> list[ET._Element] | None:
    """Insert plain text around and between citation wrappers."""
    # Do not split a renamed label such as "References" after "Reference".
    if (before and before[-1].isalnum()) or (after and after[0].isalnum()):
        return None
    ns = ET.QName(first_node).namespace
    word = ns == "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    # Word wraps runs in a hyperlink. DrawingML puts the link on the run itself.
    tag = f"{{{ns}}}hyperlink" if word else f"{{{ns}}}r"
    first, last = (next(node.iterancestors(tag), None) for node in (first_node, last_node))
    if first is None or last is None or first.getparent() is not last.getparent():
        return None
    # Validate all insertion points before changing the paragraph.
    insertions = [(before, first.addprevious), (after, last.addnext)]
    for node, value in gaps:
        right = next(node.iterancestors(tag), None)
        if right is None or right.getparent() is not first.getparent():
            return None
        insertions.append((value, right.addprevious))
    added = []
    for value, insert in insertions:
        if value:
            run = ET.Element(f"{{{ns}}}r")
            text = ET.SubElement(run, f"{{{ns}}}t")
            text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            text.text = value
            insert(run)
            added.append(text)
    return added


def _edit_paragraph_runs(nodes: list[ET._Element], old: str, new: str) -> list[ET._Element]:
    """Keep citation labels in order and return any newly inserted text nodes."""
    groups = [(key is not None, list(group)) for key, group in groupby(
        (node for node in nodes if node.text), key=_citation_group)]
    linked_runs = [runs for linked, runs in groups if linked]
    if not linked_runs:
        _edit_run_span(nodes, old, new)
        return []

    # Plan all spans before mutating XML. Leave each destination on its original run.
    labels = ["".join(node.text for node in runs) for runs in linked_runs]
    positions = _citation_positions(new, labels)
    if positions is None or _citation_positions(old, labels) is None:
        _edit_run_span(nodes, old, new)
        return []
    # A citation at a paragraph boundary has no plain run for added prose.
    before = new[:positions[0]] if groups[0][0] else ""
    after = new[positions[-1] + len(labels[-1]):] if groups[-1][0] else ""
    if len(groups) == 2 and len(linked_runs) == 1 and not (before or after):
        _edit_run_span(nodes, old, new)
        return []
    anchors = iter(zip(labels, positions))
    edits = []
    gaps = []
    cursor = 0
    plain = []
    for linked, runs in groups:
        if not linked:
            plain = runs
            continue
        label, position = next(anchors)
        if plain:
            edits.append((plain, new[cursor:position]))
        elif cursor and position > cursor:
            gaps.append((runs[0], new[cursor:position]))
        cursor = position + len(label)
        plain = []
    if plain:
        edits.append((plain, new[cursor:]))
    added = []
    if before or after or gaps:
        added = _add_citation_prose(linked_runs[0][0], linked_runs[-1][-1], before, after, gaps)
        if added is None:
            _edit_run_span(nodes, old, new)
            return []
    for runs, replacement in edits:
        original = "".join(node.text for node in runs)
        if original != replacement:
            _edit_run_span(runs, original, replacement)
    return added


def _edit_run_span(nodes: list[ET._Element], old: str, new: str) -> None:
    """Keep unchanged prefix and suffix text in their original Office runs."""
    start = 0
    while start < min(len(old), len(new)) and old[start] == new[start]:
        start += 1
    end, new_end = len(old), len(new)
    while end > start and new_end > start and old[end - 1] == new[new_end - 1]:
        end -= 1
        new_end -= 1
    offsets = list(accumulate((len(node.text or "") for node in nodes), initial=0))
    first = bisect_right(offsets, min(start, len(old) - 1)) - 1
    last = bisect_right(offsets, end - 1) - 1 if end > start else first
    # At a plain-text/citation boundary, insert into the plain run if possible.
    if start == end and start == offsets[first] and start:
        left = bisect_right(offsets, start - 1) - 1
        if _linked_text(nodes[first]) and not _linked_text(nodes[left]):
            first = last = left
    for index in range(first, last + 1):
        prefix = old[offsets[index]:start] if index == first else ""
        suffix = old[end:offsets[index + 1]] if index == last else ""
        nodes[index].text = prefix + (new[start:new_end] if index == first else "") + suffix
        nodes[index].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


def _edit_segments(nodes: list[ET._Element], ns: str, new: str, *,
                   explicit_spacing: bool) -> list[tuple[list[ET._Element], str]]:
    """Reuse native separators when the replacement follows the source layout."""
    text_tag = f"{{{ns}}}t"
    text_nodes = [node for node in nodes if node.tag == text_tag]
    if len(text_nodes) == len(nodes):
        return [(text_nodes, new)]

    # PowerPoint tabs are literal text. Word stores them as separate elements.
    pattern = r"(\r\n|[\r\n\t])" if "wordprocessingml" in ns else r"(\r\n|[\r\n])"
    parts = re.split(pattern, new)
    separators = [node for node in nodes if node.tag != text_tag]
    if _review_text(separators, ns) != "".join("\t" if part == "\t" else "\n" for part in parts[1::2]):
        # Only newer missions supplied visible separators to the author. Rebuild
        # ordinary breaks from that replacement instead of applying them twice.
        if explicit_spacing:
            if any(node.get(f"{{{ns}}}type") in {"page", "column"} for node in separators):
                raise ValueError("Keep the existing page or column breaks when editing this paragraph.")
            for node in separators:
                node.getparent().remove(node)
        return [(text_nodes, new)]

    groups = [[]]
    for node in nodes:
        if node.tag == text_tag:
            groups[-1].append(node)
        else:
            groups.append([])
    segments = []
    for index, (group, replacement) in enumerate(zip(groups, parts[::2])):
        if not any(node.text for node in group):
            if replacement:
                # Empty fields have no text run. Anchor them beside the existing separator.
                anchor = separators[index - 1] if index else separators[0]
                text = ET.Element(text_tag)
                text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                text.text = replacement
                if "wordprocessingml" in ns:
                    sibling = text
                else:
                    sibling = ET.Element(f"{{{ns}}}r")
                    sibling.append(text)
                if index:
                    anchor.addnext(sibling)
                else:
                    anchor.addprevious(sibling)
            continue
        segments.append((group, replacement))
    return segments


def edited_output(data: bytes, filename: str, mission: dict) -> bytes:
    """Apply validated exact-text edits to a new package; never invent edit targets."""
    if mission.get("status") != "completed":
        raise ValueError("Complete the mission before exporting edits.")
    raw = mission["steps"][-1]["output"].strip()
    if raw.startswith("```json") and raw.endswith("```"):
        raw = raw[7:-3].strip()
    def unique_fields(pairs: list[tuple[str, object]]) -> dict:
        """Reject duplicate edit fields rather than allowing last-value-wins parsing."""
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate edit field")
            result[key] = value
        return result

    try:
        payload = json.loads(raw, object_pairs_hook=unique_fields)
        if not isinstance(payload, dict) or set(payload) != {"replacements"}:
            raise ValueError("Unexpected edit fields")
        edits = payload["replacements"]
        if not isinstance(edits, list) or not 1 <= len(edits) <= 100:
            raise ValueError
        preserve_spacing = mission.get("office_edit_version") == 2
        paragraphs = office_paragraphs(data, filename, preserve_spacing=preserve_spacing)
        replacements = {}
        for edit in edits:
            if not isinstance(edit, dict) or set(edit) != {"old", "new"}:
                raise ValueError("Unexpected replacement fields")
            old, new = edit["old"], edit["new"]
            if not isinstance(old, str) or not isinstance(new, str) or not old or len(new) > 12000 or old in replacements or paragraphs.count(old) != 1:
                raise ValueError
            replacements[old] = new
    except (ValueError, TypeError, KeyError) as exc:
        raise ValueError("The proposed edits are invalid or ambiguous. Ask for JSON replacements targeting unique, exact source paragraphs.") from exc
    if all(old == new for old, new in replacements.items()):
        raise ValueError("The proposed edits leave all source text unchanged. Request at least one changed paragraph.")
    spacing_budget = MAX_UPLOAD
    # Reuse the package security checks before constructing the replacement copy.
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as destination:
        for item in source.infolist():
            content = source.read(item.filename)
            validate_office_part(item.filename, content)
            if item.filename == "word/document.xml" or (item.filename.startswith("ppt/slides/slide") and item.filename.endswith(".xml")):
                root = ET.fromstring(content, parser=ET.XMLParser(resolve_entities=False, no_network=True))
                ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main" if item.filename.startswith("word/") else "http://schemas.openxmlformats.org/drawingml/2006/main"
                changed = False
                spacing_nodes = []
                for nodes in _paragraph_runs(root, ns, preserve_spacing=True):
                    # Older missions received keys with native separators omitted.
                    old = (_review_text(nodes, ns) if preserve_spacing else
                           "".join(node.text or "" for node in nodes if node.tag == f"{{{ns}}}t"))
                    if old not in replacements or old == replacements[old]:
                        continue
                    changed = True
                    segments = _edit_segments(nodes, ns, replacements[old], explicit_spacing=preserve_spacing)
                    for group, replacement in segments:
                        original = [node.text for node in group]
                        value = "".join(text or "" for text in original)
                        if value == replacement:
                            continue
                        added = _edit_paragraph_runs(group, value, replacement)
                        spacing_nodes.extend(added)
                        spacing_nodes.extend(node for node, text in zip(group, original) if node.text != text)
                # Split after matching all paragraphs so generated lines cannot become edit targets.
                for node in spacing_nodes:
                    if item.filename == "word/document.xml":
                        _word_spacing(node, ns)
                    else:
                        spacing_budget = _slide_spacing(node, ns, spacing_budget)
                if changed:
                    content = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            destination.writestr(item, content)
    return output.getvalue()


if __name__ == "__main__":
    main()
