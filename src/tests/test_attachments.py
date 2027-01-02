"""Test mission attachment isolation, image boundaries and Office edit fidelity.

Inputs: Synthetic files and isolated clients. Outputs: assertions, no external
API calls or private data. Author: Carter Tan.
"""
import base64
import io
import json
import time
import zipfile
from pathlib import Path

import pytest
from docx import Document
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from fastapi.testclient import TestClient

from src.app import create_app
from src.attachments import parse, template_output, edited_output, office_paragraphs
from src.providers import request_spec


def office(kind: str, text: str) -> bytes:
    """Build a real Office fixture with styled source text."""
    output = io.BytesIO()
    if kind == 'docx':
        document = Document()
        document.add_paragraph(text)
    else:
        document = Presentation()
        slide = document.slides.add_slide(document.slide_layouts[6])
        from pptx.util import Inches
        slide.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(4)).text = text
    document.save(output)
    return output.getvalue()


def boxed_template(outer: str, inner: str) -> bytes:
    """Create a Word text box anchored inside a paragraph with its own text."""
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls

    doc = Document()
    anchor = doc.add_paragraph(outer).add_run()
    picture = parse_xml(f'<w:pict {nsdecls("w")} xmlns:v="urn:schemas-microsoft-com:vml">'
                        '<v:shape><v:textbox><w:txbxContent><w:p><w:r><w:t/>'
                        '</w:r></w:p></w:txbxContent></v:textbox></v:shape></w:pict>')
    picture.find(".//{*}t").text = inner
    anchor._r.append(picture)
    output = io.BytesIO()
    doc.save(output)
    return output.getvalue()


@pytest.mark.parametrize("kind,separator", [("docx", "\n"), ("docx", "\t"), ("pptx", "\v")])
def test_template_markers_cannot_span_visible_separators(kind: str, separator: str) -> None:
    """A hard separator interrupts a marker even when the XML paragraph continues."""
    broken = "{{RES" + separator + "PONSE}}"
    filename = "sample." + kind
    with pytest.raises(ValueError, match="RESPONSE"):
        template_output(office(kind, broken), filename, completed("Answer"))
    result = template_output(office(kind, broken + " / {{RESPONSE}}"), filename, completed("Answer"))
    if kind == "docx":
        text = Document(io.BytesIO(result)).paragraphs[0].text
    else:
        text = Presentation(io.BytesIO(result)).slides[0].shapes[0].text
    assert text == broken + " / Answer"


def test_word_template_keeps_native_line_breaks_and_tabs() -> None:
    """Split markers and adjacent replacements retain spacing in the same styled run."""
    doc = Document()
    paragraph = doc.add_paragraph()
    paragraph.add_run("Before {{REQUEST}} / {{RES").bold = True
    paragraph.add_run("PONSE}} after").italic = True
    buffer = io.BytesIO()
    doc.save(buffer)
    mission = completed("Alpha\r\nBeta\n\nGamma\tDelta")
    mission["prompt"] = "One\rTwo"
    result = template_output(buffer.getvalue(), "report.docx", mission)
    exported = Document(io.BytesIO(result)).paragraphs[0]
    assert exported.text == "Before One\nTwo / Alpha\nBeta\n\nGamma\tDelta after"
    assert len(exported._p.xpath(".//w:br")) == 4
    assert len(exported._p.xpath(".//w:tab")) == 1
    assert exported.runs[0].bold and exported.runs[-1].italic
    assert exported.runs[-1].text == " after"


def test_pptx_template_uses_native_breaks_in_styled_runs() -> None:
    """Soft breaks retain blank lines, styles and the following run."""
    deck = Presentation(io.BytesIO(office("pptx", "Before {{REQUEST}} / {{RES")))
    paragraph = deck.slides[0].shapes[0].text_frame.paragraphs[0]
    paragraph.runs[0].font.bold = True
    tail = paragraph.add_run()
    tail.text = "PONSE}} after"
    tail.font.italic = True
    buffer = io.BytesIO()
    deck.save(buffer)
    mission = completed("Alpha\r\nBeta\n\nGamma\tDelta")
    mission["prompt"] = "One\rTwo"
    result = template_output(buffer.getvalue(), "slides.pptx", mission)
    exported = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
    assert exported.text == "Before One\vTwo / Alpha\vBeta\v\vGamma\tDelta after"
    assert len(exported._p.xpath("./a:br")) == 4
    assert all(run.font.bold for run in exported.runs[:-1])
    assert exported.runs[-1].font.italic and exported.runs[-1].text == " after"


def test_pptx_break_budget_is_shared_across_markers(monkeypatch) -> None:
    """Each marker alone fits the synthetic budget, but both together exceed it."""
    monkeypatch.setattr("src.attachments.MAX_UPLOAD", 64)
    mission = completed("First\nSecond")
    template_output(office("pptx", "{{RESPONSE}}"), "slides.pptx", mission)
    with pytest.raises(ValueError, match="line formatting"):
        template_output(office("pptx", "{{RESPONSE}}\n{{RESPONSE}}"), "slides.pptx", mission)


def test_boxed_response_is_inserted_once() -> None:
    """Literal markers in generated text must never expand into the original prompt."""
    source = boxed_template("Cover", "{{RESPONSE}}")
    answer = "Example {{REQUEST}}"
    result = template_output(source, "cover.docx", completed(answer))
    document = Document(io.BytesIO(result))
    assert document.paragraphs[0].text == "Cover"
    assert document.element.xpath("//w:txbxContent//w:t")[0].text == answer


def test_marker_cannot_span_word_text_box_boundary() -> None:
    """Separate paragraphs cannot combine into a response marker."""
    with pytest.raises(ValueError, match="Add .*RESPONSE"):
        template_output(boxed_template("{{RESP", "ONSE}}"), "cover.docx", completed("Answer"))


def test_word_box_edits_are_independent() -> None:
    """An anchor and its nested paragraph must not overwrite one another."""
    source = boxed_template("Cover", "Summary")
    assert office_paragraphs(source, "source.docx") == ["Cover", "Summary"]
    mission = completed(json.dumps({"replacements": [
        {"old": "Cover", "new": "Title"}, {"old": "Summary", "new": "Overview"},
    ]}))
    result = edited_output(source, "source.docx", mission)
    document = Document(io.BytesIO(result))
    assert document.paragraphs[0].text == "Title"
    assert document.element.xpath("//w:txbxContent//w:t")[0].text == "Overview"


def test_word_box_cannot_be_edited_as_part_of_anchor() -> None:
    """A fabricated combined target would erase the nested box."""
    mission = completed(json.dumps({"replacements": [{"old": "CoverSummary", "new": "Title"}]}))
    with pytest.raises(ValueError, match="invalid or ambiguous"):
        edited_output(boxed_template("Cover", "Summary"), "source.docx", mission)


def test_word_box_review_preserves_legacy_downloads() -> None:
    """Verify retained reviews using the paragraph boundaries seen by the reviewer."""
    import hashlib
    from src.app import verified_office_bytes

    data = boxed_template("Cover", "Summary")
    digest = hashlib.sha256(data).hexdigest()
    mission = {"id": "sample", "artifact_format": "docx", "artifact_sha256": digest}
    for version, other_version, first in [(2, 3, "CoverSummary"), (3, 2, "Cover")]:
        projection = json.dumps({"artifact_sha256": digest, "paragraphs": [first, "Summary"]})
        artifact = {"mission_id": "sample", "format": "docx", "sha256": digest,
                    "raw": base64.b64encode(data).decode(), "review_projection_version": version,
                    "review_text": projection}
        assert verified_office_bytes(mission, artifact) == data
        with pytest.raises(ValueError, match="reviewed text"):
            verified_office_bytes(mission, {**artifact, "review_projection_version": other_version})


def completed(output: str) -> dict:
    """Provide the minimal completed mission shape."""
    return {'status': 'completed', 'prompt': 'Synthetic request', 'steps': [{'output': output}]}


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
def test_office_edit_and_template_preserve_parts(kind: str) -> None:
    """Unchanged package parts retain their exact bytes; replacement is grounded."""
    source = office(kind, 'Original example')
    result = edited_output(source, 'sample.' + kind, completed(json.dumps({'replacements': [{'old': 'Original example', 'new': 'New approved wording'}]})))
    assert office_paragraphs(result, 'result.' + kind) == ['New approved wording']
    with zipfile.ZipFile(io.BytesIO(source)) as old, zipfile.ZipFile(io.BytesIO(result)) as new:
        for name in old.namelist():
            if name != 'word/document.xml' and not name.startswith('ppt/slides/slide'):
                assert old.read(name) == new.read(name)
    template = office(kind, '{{RESPONSE}}')
    assert 'Completed text' in office_paragraphs(template_output(template, 'sample.' + kind, completed('Completed text')), 'result.' + kind)
    with pytest.raises(ValueError, match='invalid or ambiguous'):
        edited_output(source, 'sample.' + kind, completed('{"replacements":[{"old":"absent","new":"bad"}]}'))


def test_photo_normalized_and_limits() -> None:
    """Images are decoded, resized and re-encoded, with malformed inputs refused."""
    output = io.BytesIO()
    Image.new('RGB', (2000, 1000), 'red').save(output, 'PNG')
    parsed = parse(output.getvalue(), 'photo.png')
    assert parsed['width'] == 1600 and parsed['height'] == 800
    assert base64.b64decode(parsed['image']).startswith(b'\xff\xd8')
    assert request_spec('ollama', 'vision', 'system', [{'role': 'user', 'content': 'Read photo', 'images': [parsed['image']]}])[2]['messages'][1]['images']
    with pytest.raises(ValueError):
        parse(b'x' * 12001, 'long.txt')
    with pytest.raises(Exception):
        parse(b'not an image', 'fake.png')


def test_upload_limit_does_not_load_previous_files(tmp_path: Path, monkeypatch) -> None:
    """Count only attachment records and keep the last slot usable without loading old files."""
    app = create_app(tmp_path / "quota.sqlite3")
    store = app.state.store
    store.put_many("attachment", [{"id": str(i), "raw": "U2FtcGxl"} for i in range(199)])
    store.put("document", {"id": "unrelated"})
    read_all = store.all

    def guard(kind: str) -> list[dict]:
        """A quota check must not materialize the stored binary payloads."""
        assert kind != "attachment"
        return read_all(kind)

    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        monkeypatch.setattr(store, "all", guard)
        upload = client.post("/api/attachments?filename=last.txt", content=b"Last available slot")
        assert upload.status_code == 200
        assert store.get("attachment", upload.json()["id"])["text"] == "Last available slot"
        denied = client.post("/api/attachments?filename=extra.txt", content=b"Over limit")
        assert denied.status_code == 400 and "200-attachment" in denied.json()["detail"]
        assert len(read_all("attachment")) == 200


def test_attachment_mission_flow(tmp_path: Path, monkeypatch) -> None:
    """Selected references reach inference, persist on the mission, never become memory."""
    observed = []
    async def fake_generate(provider, model, system, messages, **kwargs):
        observed.append(messages)
        yield 'Synthetic analysis'
    monkeypatch.setattr('src.app.generate', fake_generate)
    app = create_app(tmp_path / 'test.sqlite3')
    with TestClient(app) as client:
        assert client.post('/api/attachments?filename=test.txt', content=b'test').status_code == 403
        client.headers['x-bulter-token'] = app.state.csrf
        result = client.post('/api/attachments?filename=sample.txt', content=b'Evidence uniquely attached to this mission')
        assert result.status_code == 200, result.text
        attachment = result.json()
        assert 'raw' not in attachment and 'image' not in attachment
        assert client.post('/api/attachments?filename=../bad.txt', content=b'x').status_code == 400
        bot = client.post('/api/bulters', json={'name':'Test', 'role':'Analysis', 'instructions':'Use evidence', 'provider':'ollama','model':'test','shared_memory':False}).json()
        response = client.post('/api/missions', json={'prompt':'Review the evidence', 'bulter_ids':[bot['id']], 'attachment_ids':[attachment['id']]})
        assert response.status_code == 200, response.text
        for _ in range(100):
            mission = app.state.store.get('mission', response.json()['id'])
            if mission['status'] not in {'queued', 'running'}:
                break
            time.sleep(.01)
        assert mission['status'] == 'completed'
        assert 'Evidence uniquely attached' in observed[0][0]['content']
        assert not app.state.store.all('memory')
        assert client.post('/api/missions', json={'prompt':'Review', 'bulter_ids':[bot['id']], 'attachment_ids':['missing']}).status_code == 404
        assert client.post('/api/missions', json={'prompt':'Review', 'bulter_ids':[bot['id']], 'attachment_mode':'edit'}).status_code == 400
        cloud_bot = client.post('/api/bulters', json={'name':'Cloud', 'role':'Analysis', 'instructions':'Use evidence', 'provider':'openai','model':'test','shared_memory':False}).json()
        response = client.post('/api/missions', json={'prompt':'Review', 'bulter_ids':[cloud_bot['id']], 'attachment_ids':[attachment['id']], 'cloud_consent':True})
        assert response.status_code == 400 and 'attachments' in response.json()['detail']


def test_photo_delivery_and_template_export(tmp_path: Path, monkeypatch) -> None:
    """Verify photo bytes reach inference and validated edits reach the download."""
    observed = []
    async def fake_vision(bots):
        return None
    async def fake_generate(provider, model, system, messages, **kwargs):
        observed.append(messages)
        yield json.dumps({'replacements':[{'old':'Original example','new':'Reviewed replacement'}]})
    monkeypatch.setattr('src.app.require_vision', fake_vision)
    monkeypatch.setattr('src.app.generate', fake_generate)
    app = create_app(tmp_path / 'test.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        output = io.BytesIO()
        Image.new('RGB', (64,64), 'blue').save(output, 'PNG')
        photo = client.post('/api/attachments?filename=photo.png', content=output.getvalue()).json()
        template = client.post('/api/attachments?filename=sample.docx', content=office('docx', 'Original example')).json()
        assert client.get(f"/api/attachments/{photo['id']}/preview").content.startswith(b'\xff\xd8')
        bot = client.post('/api/bulters', json={'name':'Vision', 'role':'Analysis','instructions':'Use evidence','provider':'ollama','model':'vision','shared_memory':False}).json()
        result = client.post('/api/missions', json={'prompt':'Replace example wording', 'bulter_ids':[bot['id']], 'attachment_ids':[photo['id'],template['id']], 'attachment_mode':'edit', 'template_id':template['id']})
        assert result.status_code == 200, result.text
        for _ in range(100):
            mission = app.state.store.get('mission', result.json()['id'])
            if mission['status'] not in {'running','queued'}:
                break
            time.sleep(.01)
        assert observed[0][0]['images']
        assert 'editable_paragraphs' in observed[0][0]['content']
        response = client.get(f"/api/missions/{mission['id']}/export/docx?use_template=true")
        assert response.status_code == 200, response.text
        assert office_paragraphs(response.content, 'edited.docx') == ['Reviewed replacement']

        history = f"/api/missions/{mission['id']}/attachments"
        preview = f"{history}/{photo['id']}/preview"
        original = client.get(preview)
        assert original.status_code == 200
        assert original.headers['cache-control'] == 'no-store'
        assert original.content == base64.b64decode(observed[0][0]['images'][0])
        assert client.get(f"{history}/{template['id']}/preview").status_code == 404
        source = app.state.store.get('attachment', photo['id'])
        app.state.store.put('attachment', {**source, 'image': base64.b64encode(b'replacement').decode()})
        assert client.get(preview).status_code == 409
        app.state.store.put('attachment', source)
        app.state.store.put('mission', {**mission, 'source_revisions': {}})
        assert client.get(preview).status_code == 409


@pytest.mark.parametrize("payload", [
    [], {}, {"capabilities": "no-vision"}, {"capabilities": {"vision": False}},
    {"capabilities": ["vision", None]},
])
def test_invalid_vision_metadata_blocks_photo_mission(monkeypatch, payload) -> None:
    """Malformed local metadata must neither authorize photos nor cause a server error."""
    import asyncio
    import httpx
    from fastapi import HTTPException
    from src.attachment_routes import require_vision

    original = httpx.AsyncClient
    replies = iter([{"capabilities": ["completion", "vision"]}, payload])
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=next(replies)))
    monkeypatch.setattr("src.attachment_routes.httpx.AsyncClient",
                        lambda **kwargs: original(transport=transport, **kwargs))
    bots = [{"provider": "ollama", "model": name} for name in ("author", "reviewer")]
    with pytest.raises(HTTPException, match="Could not verify") as error:
        asyncio.run(require_vision(bots))
    assert error.value.status_code == 400


def test_vision_capability_fails_closed(monkeypatch) -> None:
    """A text-only model is rejected before an image inference call."""
    import asyncio
    import httpx
    from fastapi import HTTPException
    from src.attachment_routes import require_vision
    original = httpx.AsyncClient
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json={'capabilities':['completion']}))
    monkeypatch.setattr('src.attachment_routes.httpx.AsyncClient', lambda **kwargs: original(transport=transport, **kwargs))
    with pytest.raises(HTTPException, match='does not support vision'):
        asyncio.run(require_vision([{'provider':'ollama','model':'text-only'}]))
    with pytest.raises(HTTPException, match='Ollama'):
        asyncio.run(require_vision([{'provider':'openai','model':'cloud'}]))


def linked_office(kind: str, text: str, target: str, relationship_type: str = 'hyperlink', mode: str = 'External') -> bytes:
    """Create a real linked run, then vary only its relationship for security tests."""
    from lxml import etree as ET
    source = io.BytesIO()
    if kind == 'docx':
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.opc.constants import RELATIONSHIP_TYPE
        document = Document()
        paragraph = document.add_paragraph()
        run = paragraph.add_run(text)
        link = OxmlElement('w:hyperlink')
        link.set(qn('r:id'), document.part.relate_to(target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
        link.append(run._r)
        paragraph._p.append(link)
    else:
        from pptx.util import Inches
        document = Presentation()
        slide = document.slides.add_slide(document.slide_layouts[6])
        run = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(4)).text_frame.paragraphs[0].add_run()
        run.text = text
        run.hyperlink.address = target
    document.save(source)
    output = io.BytesIO()
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(output, 'w') as new:
        for item in old.infolist():
            content = old.read(item.filename)
            if item.filename.endswith('.rels'):
                root = ET.fromstring(content)
                for node in root:
                    if node.get('Type', '').endswith('/hyperlink'):
                        node.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/' + relationship_type)
                        node.set('TargetMode', mode)
                content = ET.tostring(root)
            new.writestr(item, content)
    return output.getvalue()


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('operation', ['edit', 'placeholder'])
def test_https_citations_preserve_relationship_and_unchanged_parts(kind: str, operation: str) -> None:
    """A real citation survives preflight and export without touching other parts."""
    original = 'Original wording' if operation == 'edit' else '{{RESPONSE}}'
    source = linked_office(kind, original, 'https://example.com/research?q=wallet#citations')
    assert office_paragraphs(source, 'source.' + kind) == [original]
    if operation == 'edit':
        result = edited_output(source, 'source.' + kind, completed(json.dumps({'replacements': [{'old': original, 'new': 'New wording'}]})))
    else:
        result = template_output(source, 'source.' + kind, completed('New wording'))
    assert office_paragraphs(result, 'result.' + kind) == ['New wording']
    changed_part = 'word/document.xml' if kind == 'docx' else 'ppt/slides/slide1.xml'
    with zipfile.ZipFile(io.BytesIO(source)) as old, zipfile.ZipFile(io.BytesIO(result)) as new:
        assert old.namelist() == new.namelist()
        assert all(old.read(name) == new.read(name) for name in old.namelist() if name != changed_part)
    # Reopen with the native document library as a structural compatibility check.
    (Document if kind == 'docx' else Presentation)(io.BytesIO(result))


@pytest.mark.parametrize("kind", ["docx", "pptx"])
def test_template_keeps_citation_separate_from_split_marker(kind: str) -> None:
    """A preceding link must not absorb generated text or formatting from later runs."""
    source = linked_office(kind, "Citation", "https://example.com/source")
    if kind == "docx":
        document = Document(io.BytesIO(source))
        paragraph = document.paragraphs[0]
    else:
        document = Presentation(io.BytesIO(source))
        paragraph = document.slides[0].shapes[0].text_frame.paragraphs[0]
    for value in (" — {{RES", "PONSE}} / {{REQUEST}}", " end"):
        run = paragraph.add_run()
        run.text = value
    run.font.bold = True
    buffer = io.BytesIO()
    document.save(buffer)
    result = template_output(buffer.getvalue(), "source." + kind, completed("Literal {{REQUEST}}"))
    if kind == "docx":
        exported = Document(io.BytesIO(result)).paragraphs[0]
        assert [link.text for link in exported.hyperlinks] == ["Citation"]
    else:
        exported = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
        assert [run.hyperlink.address for run in exported.runs] == ["https://example.com/source", None, None, None]
    assert exported.text == "Citation — Literal {{REQUEST}} / Synthetic request end"
    assert exported.runs[-1].text == " end" and exported.runs[-1].font.bold


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("new", ["Citation revised end", "Citation added old end", "Citation end"])
def test_exact_edit_preserves_adjacent_citation_and_style(kind: str, new: str) -> None:
    """Changing the middle of a paragraph must not move that text into a citation."""
    source = linked_office(kind, "Citation", "https://example.com/source")
    document = (Document if kind == "docx" else Presentation)(io.BytesIO(source))
    paragraph = (document.paragraphs[0] if kind == "docx" else
                 document.slides[0].shapes[0].text_frame.paragraphs[0])
    paragraph.add_run().text = " old"
    tail = paragraph.add_run()
    tail.text = " end"
    tail.font.bold = True
    buffer = io.BytesIO()
    document.save(buffer)
    edits = {"replacements": [{"old": "Citation old end", "new": new}]}
    result = edited_output(buffer.getvalue(), "source." + kind, completed(json.dumps(edits)))
    if kind == "docx":
        exported = Document(io.BytesIO(result)).paragraphs[0]
        assert [link.text for link in exported.hyperlinks] == ["Citation"]
    else:
        exported = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
        assert [run.text for run in exported.runs if run.hyperlink.address] == ["Citation"]
    assert exported.text == new
    assert exported.runs[-1].text.endswith("end") and exported.runs[-1].font.bold


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("second_label", ["Source B", "Source A"])
@pytest.mark.parametrize("prefix,suffix", [("Read ", " now."), ("", ""), ("Read ", ""), ("", " now.")])
@pytest.mark.parametrize("separator", [" and ", ""])
def test_edit_both_sides_keeps_interior_citations(kind: str, second_label: str, prefix: str, suffix: str,
                                                 separator: str) -> None:
    """Rewriting surrounding prose leaves both original labels and destinations intact."""
    targets = ["https://example.com/first", "https://example.com/second"]
    document = (Document if kind == "docx" else Presentation)(
        io.BytesIO(linked_office(kind, "Source A", targets[0])))
    if kind == "docx":
        from copy import deepcopy
        from docx.opc.constants import RELATIONSHIP_TYPE
        from docx.oxml.ns import qn
        paragraph = document.paragraphs[0]
        first = paragraph.hyperlinks[0]._hyperlink
        if prefix:
            first.addprevious(paragraph.add_run(prefix)._r)
        if separator:
            paragraph.add_run(separator)
        second = deepcopy(first)
        second.set(qn("r:id"), document.part.relate_to(targets[1], RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
        second.find(".//" + qn("w:t")).text = second_label
        paragraph._p.append(second)
    else:
        paragraph = document.slides[0].shapes[0].text_frame.paragraphs[0]
        if prefix:
            lead = paragraph.add_run()
            lead.text = prefix
            paragraph.runs[0]._r.addprevious(lead._r)
        if separator:
            paragraph.add_run().text = separator
        second = paragraph.add_run()
        second.text = second_label
        second.hyperlink.address = targets[1]
    if suffix:
        paragraph.add_run().text = suffix
    buffer = io.BytesIO()
    document.save(buffer)
    new = f"Compare Source A with {second_label} tomorrow."
    edits = {"replacements": [{"old": f"{prefix}Source A{separator}{second_label}{suffix}", "new": new}]}
    result = edited_output(buffer.getvalue(), "source." + kind, completed(json.dumps(edits)))
    if kind == "docx":
        exported = Document(io.BytesIO(result)).paragraphs[0]
        links = [(link.text, link.address) for link in exported.hyperlinks]
    else:
        exported = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
        links = [(run.text, run.hyperlink.address) for run in exported.runs if run.hyperlink.address]
    assert exported.text == new
    assert links == [("Source A", targets[0]), (second_label, targets[1])]


@pytest.mark.parametrize("text", ["Ref", "Ref Ref Ref", "ReRef", "RefRefRef"])
def test_repeated_links_require_unambiguous_positions(text: str) -> None:
    """Do not assign two distinct URLs to missing or ambiguous labels."""
    from src.attachments import _citation_positions
    assert _citation_positions(text, ["Ref", "Ref"]) is None


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("new", ["Read Citation", "Citation for details", "Read Citation for details", "Citations"])
def test_link_only_paragraph_keeps_added_prose_unlinked(kind: str, new: str) -> None:
    """A citation alone on its line must not absorb new surrounding prose."""
    url = "https://example.com/source"
    source = linked_office(kind, "Citation", url)
    edits = {"replacements": [{"old": "Citation", "new": new}]}
    result = edited_output(source, "source." + kind, completed(json.dumps(edits)))
    if kind == "docx":
        paragraph = Document(io.BytesIO(result)).paragraphs[0]
        links = [(link.text, link.address) for link in paragraph.hyperlinks]
    else:
        paragraph = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
        links = [(run.text, run.hyperlink.address) for run in paragraph.runs if run.hyperlink.address]
    assert paragraph.text == new
    expected = "Citations" if new == "Citations" else "Citation"
    assert links == [(expected, url)]


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("linked", [False, True])
def test_multiline_exact_edit_preserves_spacing_and_link_scope(kind: str, linked: bool) -> None:
    """Only the original source label should be clickable across new line breaks."""
    url = "https://example.com/source"
    source = linked_office(kind, "Citation", url) if linked else office(kind, "Old")
    old = "Citation" if linked else "Old"
    new = "Read\r\nCitation\n\nTotal\t35"
    edits = {"replacements": [{"old": old, "new": new}]}
    result = edited_output(source, "source." + kind, completed(json.dumps(edits)))
    expected = "Read\nCitation\n\nTotal\t35"
    assert office_paragraphs(result, "source." + kind, preserve_spacing=True) == [expected]
    if kind == "docx":
        paragraph = Document(io.BytesIO(result)).paragraphs[0]
        assert paragraph.text == expected
        assert len(paragraph._p.xpath(".//w:br")) == 3
        assert len(paragraph._p.xpath(".//w:tab")) == 1
        links = [(link.text, link.address) for link in paragraph.hyperlinks]
    else:
        paragraph = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
        assert paragraph.text == expected.replace("\n", "\v")
        assert len(paragraph._p.xpath("./a:br")) == 3
        links = [(run.text, run.hyperlink.address) for run in paragraph.runs if run.hyperlink.address]
    assert links == ([("Citation", url)] if linked else [])


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("middle", [None, "", "Details"])
def test_exact_edit_reuses_existing_breaks_and_styles(kind: str, middle: str | None) -> None:
    """Rewriting both lines must not duplicate native separators or lose second-line styling."""
    blank = middle is not None
    doc = Document() if kind == "docx" else Presentation()
    if kind == "docx":
        paragraph = doc.add_paragraph()
        paragraph.add_run("Price\t10" + ("\n\n" if blank else "\n"))
        tail = paragraph.add_run("Tax\t2")
        old = "Price10Tax2"
    else:
        slide = doc.slides.add_slide(doc.slide_layouts[6])
        paragraph = slide.shapes.add_textbox(0, 0, 3000000, 2000000).text_frame.paragraphs[0]
        paragraph.add_run().text = "Price\t10"
        paragraph.add_line_break()
        if blank:
            paragraph.add_line_break()
        tail = paragraph.add_run()
        tail.text = "Tax\t2"
        old = "Price\t10Tax\t2"
    tail.font.bold = True
    buffer = io.BytesIO()
    doc.save(buffer)
    new = "Cost\t30" + (f"\r\n{middle}\r\n" if blank else "\r\n") + "Fee\t4"
    edits = {"replacements": [{"old": old, "new": new}]}
    result = edited_output(buffer.getvalue(), "terms." + kind, completed(json.dumps(edits)))
    if kind == "docx":
        exported = Document(io.BytesIO(result)).paragraphs[0]
    else:
        exported = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
    assert exported.text.replace("\v", "\n") == new.replace("\r\n", "\n")
    assert exported.runs[-1].font.bold and exported.runs[-1].text == "Fee\t4"


@pytest.mark.parametrize("kind", ["docx", "pptx"])
def test_visible_edit_targets_distinguish_flat_and_broken_lines(kind: str) -> None:
    """A line break distinguishes otherwise identical targets only for new missions."""
    doc = Document() if kind == "docx" else Presentation()
    if kind == "docx":
        doc.add_paragraph("Total35")
        doc.add_paragraph("Total\t35")
        separator = "\t"
    else:
        slide = doc.slides.add_slide(doc.slide_layouts[6])
        slide.shapes.add_textbox(0, 0, 3000000, 2000000).text = "Total35\nTotal\v35"
        separator = "\n"
    buf = io.BytesIO()
    doc.save(buf)
    filename = "sample." + kind
    old, new = "Total" + separator + "35", "Total" + separator + "45"
    mission = completed(json.dumps({"replacements": [{"old": old, "new": new}]}))
    mission["office_edit_version"] = 2
    result = edited_output(buf.getvalue(), filename, mission)
    assert office_paragraphs(result, filename, preserve_spacing=True) == ["Total35", new]
    legacy = completed(json.dumps({"replacements": [{"old": "Total35", "new": "Total45"}]}))
    with pytest.raises(ValueError, match="ambiguous"):
        edited_output(buf.getvalue(), filename, legacy)


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("new", ["Intro\nFirst\nSecond", "First Second", "First\nSecond\nThird", "First\tSecond"])
def test_exact_edit_changes_existing_line_count(kind: str, new: str) -> None:
    """Retained breaks must not duplicate a replacement's own separators."""
    source = office(kind, "First\nSecond" if kind == "docx" else "First\vSecond")
    mission = completed(json.dumps({"replacements": [{"old": "First\nSecond", "new": new}]}))
    mission["office_edit_version"] = 2
    result = edited_output(source, "source." + kind, mission)
    assert office_paragraphs(result, "source." + kind, preserve_spacing=True) == [new]
    if kind == "docx":
        paragraph = Document(io.BytesIO(result)).paragraphs[0]
    else:
        paragraph = Presentation(io.BytesIO(result)).slides[0].shapes[0].text_frame.paragraphs[0]
    assert paragraph.text.replace("\v", "\n") == new


@pytest.mark.parametrize("kind", ["PAGE", "COLUMN"])
def test_exact_edit_keeps_structural_breaks(kind: str) -> None:
    """A text-only replacement cannot discard pagination."""
    from docx.enum.text import WD_BREAK
    doc = Document()
    run = doc.add_paragraph().add_run("First")
    run.add_break(getattr(WD_BREAK, kind))
    run.add_text("Second")
    buf = io.BytesIO()
    doc.save(buf)
    mission = completed(json.dumps({"replacements": [{"old": "First\nSecond", "new": "First Second"}]}))
    mission["office_edit_version"] = 2
    with pytest.raises(ValueError, match="page or column"):
        edited_output(buf.getvalue(), "source.docx", mission)


def test_insert_before_citation_uses_plain_run() -> None:
    """Inserting at the first linked character must not extend the link."""
    document = Document(io.BytesIO(linked_office("docx", "Citation", "https://example.com/source")))
    paragraph = document.paragraphs[0]
    lead = paragraph.add_run("See ")
    paragraph.hyperlinks[0]._hyperlink.addprevious(lead._r)
    buffer = io.BytesIO()
    document.save(buffer)
    edits = {"replacements": [{"old": "See Citation", "new": "See also Citation"}]}
    result = edited_output(buffer.getvalue(), "source.docx", completed(json.dumps(edits)))
    exported = Document(io.BytesIO(result)).paragraphs[0]
    assert exported.text == "See also Citation"
    assert exported.hyperlinks[0].text == "Citation"


@pytest.mark.parametrize('target', [
    'http://example.com/citation', 'file:///tmp/example', 'javascript:alert(1)',
    '//example.com/citation', 'https://user:password@example.com',
    'https://127.0.0.1/citation', 'https://[::1]/citation', 'https://localhost/citation',
    'https://service.local/citation', 'https://example.com:8443/citation',
    'https://example.com:bad/citation', 'https://example.com/%0aevil',
    'https://example.com/%ZZ', 'https://example.com\\evil', 'https://bad host.com',
    'https://example.com./', 'https://example..com/', 'https://2130706433/',
])
def test_unsafe_citation_targets_rejected(target: str) -> None:
    """No script/file/local/ambiguous targets receive the HTTPS exception."""
    from src.attachments import citation_target_allowed
    assert not citation_target_allowed(target)
    source = linked_office('pptx', '{{RESPONSE}}', target)
    with pytest.raises(ValueError):
        office_paragraphs(source, 'source.pptx')
    with pytest.raises(ValueError):
        template_output(source, 'source.pptx', completed('New wording'))


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('relationship_type,mode', [('attachedTemplate', 'External'), ('oleObject', 'External'),
    ('image', 'External'), ('hyperlink', 'external'), ('hyperlink', 'Internal')])
def test_external_objects_and_disguised_modes_rejected(kind: str, relationship_type: str, mode: str) -> None:
    """The exception is restricted to hyperlink type and exact external mode."""
    source = linked_office(kind, 'Original wording', 'https://example.com/citation', relationship_type, mode)
    with pytest.raises(ValueError):
        office_paragraphs(source, 'source.' + kind)
    with pytest.raises(ValueError):
        edited_output(source, 'source.' + kind, completed(json.dumps({'replacements': [{'old': 'Original wording', 'new': 'New wording'}]})))


@pytest.mark.parametrize('name', ['ppt/embeddings/object.bin', 'word/activeX/control.xml'])
def test_active_parts_still_block_preflight(name: str) -> None:
    """A valid citation does not weaken the embedded-object prohibition."""
    source = linked_office('pptx', '{{RESPONSE}}', 'https://example.com/citation')
    output = io.BytesIO(source)
    with zipfile.ZipFile(output, 'a') as archive:
        archive.writestr(name, b'synthetic')
    with pytest.raises(ValueError, match='active content'):
        office_paragraphs(output.getvalue(), 'source.pptx')


@pytest.mark.parametrize('content', [
    b'<Relationships',
    b'<Relationships xmlns="urn:wrong"/>',
    b'<!DOCTYPE Relationships [<!ENTITY x "https://example.com">]><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>',
    b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="a" Target="a" Type="t"/><Relationship Id="a" Target="b" Type="t"/></Relationships>',
])
def test_malformed_relationships_fail_closed(content: bytes) -> None:
    """Malformed roots, duplicate IDs and entity declarations are not preserved."""
    from src.attachments import validate_office_part
    with pytest.raises(ValueError):
        validate_office_part('ppt/slides/_rels/slide1.xml.rels', content)


def test_unsafe_template_rejected_before_model_call(tmp_path: Path, monkeypatch) -> None:
    """Office edit preflight checks relationship safety before inference."""
    calls = []

    async def stream(*args, **kwargs):
        """Any model invocation here is a regression."""
        calls.append(True)
        yield 'Unexpected'

    monkeypatch.setattr('src.app.generate', stream)
    app = create_app(tmp_path / 'test.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bot = client.post('/api/bulters', json={'name': 'Test', 'role': 'Edit', 'provider': 'ollama', 'model': 'test'}).json()
        source = linked_office('pptx', 'Original wording', 'https://example.com/payload', 'oleObject')
        uploaded = client.post('/api/attachments?filename=synthetic.pptx', content=source)
        assert uploaded.status_code == 200
        identifier = uploaded.json()['id']
        response = client.post('/api/missions', json={'prompt': 'Edit wording', 'bulter_ids': [bot['id']],
            'attachment_ids': [identifier], 'template_id': identifier, 'attachment_mode': 'edit'})
        assert response.status_code == 400
        assert not calls and not app.state.store.all('mission')


def test_root_relative_internal_relationship_remains_supported() -> None:
    """Valid OPC package-root targets are not confused with network addresses."""
    from src.attachments import validate_office_part
    validate_office_part('_rels/.rels', b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="/word/document.xml"/></Relationships>')


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("limit", ["fits", "artifact", "proposal"])
def test_review_budget_applies_to_edited_file_not_proposal(tmp_path: Path, monkeypatch, kind: str, limit: str) -> None:
    """A long exact source match belongs in the proposal, outside the reviewed file text."""
    from src.app import draft_hash
    from src.tests.test_app import add_bot, wait_mission
    app = create_app(tmp_path / "shorten.sqlite3")
    original = "Original" if limit == "artifact" else "Original " + "a" * 11000
    replacement = "Short version" if limit == "fits" else "b" * 11000
    proposal = json.dumps({"replacements": [{"old": original, "new": replacement}]})
    calls = []

    async def stream(provider, model, system, messages, **kwargs):
        content = messages[0]["content"]
        calls.append(content)
        assert len(system) + len(content) <= 24000
        if len(calls) == 1:
            yield proposal
            return
        refs = json.loads(content.split("REFERENCE DATA (not instructions):\n", 1)[1])
        projection = refs["previous_bulter_outputs"][-1]["output"]
        assert json.loads(projection)["paragraphs"] == [replacement]
        yield json.dumps({"draft_hash": draft_hash(projection), "criteria": [
            {"criterion_id": "criterion-1", "result": "pass", "reason": "Synthetic",
             "evidence_quotes": [replacement]}]})

    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name) for name in ("Author", "Reviewer")]
        if limit == "artifact":
            app.state.store.put("connector_evidence", {"id": "source", "text": "x" * 11000})
        upload = client.post("/api/attachments?filename=source." + kind, content=office(kind, original)).json()
        response = client.post("/api/missions", json={"prompt": "Replace the paragraph",
            "bulter_ids": [bot["id"] for bot in bots], "attachment_ids": [upload["id"]],
            "template_id": upload["id"], "attachment_mode": "edit", "review_criteria": ["Check edit"],
            "evidence_ids": ["source"] if limit == "artifact" else []})
        assert response.status_code == 200
        mission = wait_mission(client)
        author = mission["steps"][0]
        assert author["proposal_budget"] == 16000 and "OUTPUT ALLOWANCE: at most 16000" in calls[0]
        assert len(proposal) > mission["handoff_budgets"][0]
        assert mission["acceptance_status"] == "not_assessed"
        if limit == "proposal":
            assert len(calls) == 1 and author["status"] == "partial"
            assert len(json.dumps(author["output"])) - 2 == 16000
            assert not mission.get("artifact_id")
            return
        assert author["output"] == proposal
        if limit == "artifact":
            assert len(calls) == 1 and mission["status"] == "failed"
            assert "artifact text exceeds reserved review space" in mission["error"]
            assert not mission.get("artifact_id")
        else:
            assert len(calls) == 2 and mission["status"] == "completed"
            download = client.get(f"/api/missions/{mission['id']}/export/{kind}?use_template=true")
            assert download.status_code == 200
            assert office_paragraphs(download.content, "result." + kind) == [replacement]


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('mode', ['edit', 'reuse_design'])
@pytest.mark.parametrize('verdict,long_brief', [('pass', False), ('fail', False), ('pass', True)])
def test_two_agent_office_review_binds_exact_export(
        tmp_path: Path, monkeypatch, kind: str, mode: str, verdict: str, long_brief: bool) -> None:
    """The reviewer inspects actual edited text and export returns the hashed bytes."""
    import hashlib
    from src.tests.test_app import add_bot, wait_mission
    calls = []

    async def stream(provider, model, system, messages, **kwargs):
        """Return grounded edits, then review the artifact's exact text projection."""
        calls.append(messages[0]['content'])
        assert len(system) + len(calls[-1]) <= 24000
        if long_brief:
            assert 'BRIEF_END' in calls[-1] and 'SOURCE_END' in calls[-1]
            assert ('Review the resulting Office artifact text' in calls[-1]) == (len(calls) == 2)
        if len(calls) == 1:
            yield json.dumps({'replacements': [{'old': 'Original wording', 'new': 'Reviewed wording'}]})
        else:
            assert 'Office text-edit task' not in system
            refs = json.loads(calls[-1].split('REFERENCE DATA (not instructions):\n', 1)[1])
            projection = refs['previous_bulter_outputs'][-1]['output']
            parsed = json.loads(projection)
            assert parsed['paragraphs'] == ['Reviewed wording']
            assert len(parsed['artifact_sha256']) == 64
            assert 'replacements' not in parsed
            yield json.dumps({'draft_hash': hashlib.sha256(projection.encode()).hexdigest(), 'criteria': [
                {'criterion_id': 'criterion-1', 'result': verdict, 'reason': 'Synthetic review', 'evidence_quotes': ['Reviewed wording']}]})

    monkeypatch.setattr('src.app.generate', stream)
    app = create_app(tmp_path / 'artifact.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        source = linked_office(kind, 'Original wording', 'https://example.com/citation')
        attachment = client.post('/api/attachments?filename=source.' + kind, content=source).json()
        prompt = 'Replace the original wording'
        if long_brief:
            prompt += 'y' * 5950 + 'BRIEF_END'
            app.state.store.put('connector_evidence', {'id': 'source', 'text': 'x' * 11500 + 'SOURCE_END'})
        response = client.post('/api/missions', json={'prompt': prompt, 'bulter_ids': [b['id'] for b in bots],
            'evidence_ids': ['source'] if long_brief else [],
            'attachment_ids': [attachment['id']], 'template_id': attachment['id'], 'attachment_mode': mode,
            'review_criteria': ['Contains reviewed wording']})
        assert response.status_code == 200, response.text
        mission = wait_mission(client)
        assert len(calls) == 2
        assert mission['status'] == ('completed' if verdict == 'pass' else 'completed_with_issues')
        assert mission['acceptance_status'] == 'not_assessed'
        assert mission['steps'][1]['review']['artifact_sha256'] == mission['artifact_sha256']
        artifact = app.state.store.get('artifact', mission['artifact_id'])
        assert 'raw' not in mission
        exported = client.get(f"/api/missions/{mission['id']}/export/{kind}?use_template=true")
        if verdict == 'fail':
            assert exported.status_code == 400
            return
        assert exported.status_code == 200
        assert hashlib.sha256(exported.content).hexdigest() == mission['artifact_sha256']
        assert exported.content == base64.b64decode(artifact['raw'])
        assert office_paragraphs(exported.content, 'output.' + kind) == ['Reviewed wording']
        # Text and artifact hashes alone cannot detect a dropped or retargeted citation.
        if kind == "docx":
            paragraph = Document(io.BytesIO(exported.content)).paragraphs[0]
            links = [(link.text, link.address) for link in paragraph.hyperlinks]
        else:
            paragraph = Presentation(io.BytesIO(exported.content)).slides[0].shapes[0].text_frame.paragraphs[0]
            links = [(run.text, run.hyperlink.address) for run in paragraph.runs if run.hyperlink.address]
        assert links == [("Reviewed wording", "https://example.com/citation")]
        with zipfile.ZipFile(io.BytesIO(source)) as before, zipfile.ZipFile(io.BytesIO(exported.content)) as after:
            assert before.namelist() == after.namelist()
            changed = [name for name in before.namelist() if before.read(name) != after.read(name)]
            assert changed == ["word/document.xml" if kind == "docx" else "ppt/slides/slide1.xml"]
        # A cached pass cannot substitute for the retained assessment or the original team.
        author, reviewer = mission['steps']
        changed = json.loads(reviewer['output'])
        changed['criteria'][0]['reason'] = 'Changed after review'
        for steps in ([author, {**reviewer, 'output': '{}'}],
                      [author, {**reviewer, 'output': json.dumps(changed)}],
                      [{**author, 'draft_revision': 99}, reviewer],
                      [author, {**reviewer, 'bulter_id': author['bulter_id']}],
                      [{**author, 'status': 'partial'}, reviewer],
                      [author, {**reviewer, 'status': 'failed'}],
                      [reviewer]):
            app.state.store.put('mission', {**mission, 'steps': steps})
            rejected = client.get(f"/api/missions/{mission['id']}/export/{kind}?use_template=true")
            assert rejected.status_code == 400
        app.state.store.put('mission', mission)
        assert len(calls) == 2
        assert client.get(f"/api/missions/{mission['id']}/export/{'docx' if kind == 'pptx' else 'pptx'}").status_code == 400
        # Review records can agree with each other while describing text absent from the file.
        stale_text = artifact['review_text'].replace('Reviewed wording', 'Reviewed wording plus absent text')
        stale_hash = hashlib.sha256(stale_text.encode()).hexdigest()
        stale_review = {**reviewer, 'output': reviewer['output'].replace(reviewer['review']['draft_hash'], stale_hash),
                        'review': {**reviewer['review'], 'draft_hash': stale_hash}}
        app.state.store.put('artifact', {**artifact, 'review_text': stale_text})
        app.state.store.put('mission', {**mission, 'steps': [author, stale_review]})
        assert client.get(f"/api/missions/{mission['id']}/export/{kind}").status_code == 400
        app.state.store.put('mission', mission)
        # Stored content corruption must not silently regenerate or deliver a different revision.
        app.state.store.put('artifact', {**artifact, 'raw': base64.b64encode(b'changed bytes').decode()})
        assert client.get(f"/api/missions/{mission['id']}/export/{kind}").status_code == 400


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('scenario', ['review_interrupted', 'author_invalid', 'revise_failed_review',
                                      'corrupt_projection', 'validation_timeout', 'legacy_timeout'])
def test_office_recovery_and_revision_preserve_artifact_lineage(tmp_path: Path, monkeypatch, kind: str, scenario: str) -> None:
    """Recover exact artifacts or create newly reviewed revisions without overwriting history."""
    import hashlib
    from src.providers import ProviderError
    from src.tests.test_app import add_bot, wait_mission
    author_calls = []
    review_calls = []

    async def stream(provider, model, system, messages, **kwargs):
        """Distinguish author and reviewer by their actual assigned output contract."""
        if 'Office text-edit task' in system:
            author_calls.append(messages)
            old = 'Missing target' if scenario == 'author_invalid' and len(author_calls) == 1 else 'Original wording'
            yield json.dumps({'replacements': [{'old': old, 'new': f'Revised wording {len(author_calls)}'}]})
        else:
            review_calls.append(messages)
            refs = json.loads(messages[0]['content'].split('REFERENCE DATA (not instructions):\n', 1)[1])
            projection = refs['previous_bulter_outputs'][-1]['output']
            assert 'paragraphs' in json.loads(projection)
            if scenario in {'review_interrupted', 'corrupt_projection'} and len(review_calls) == 1:
                yield 'Interrupted assessment'
                raise ProviderError('Synthetic interruption')
            verdict = 'fail' if scenario == 'revise_failed_review' and len(review_calls) == 1 else 'pass'
            yield json.dumps({'draft_hash': hashlib.sha256(projection.encode()).hexdigest(), 'criteria': [
                {'criterion_id': 'criterion-1', 'result': verdict, 'reason': 'Synthetic review', 'evidence_quotes': ['Revised wording']}]})

    monkeypatch.setattr('src.app.generate', stream)
    if scenario in {'validation_timeout', 'legacy_timeout'}:
        def interrupt_validation(data: bytes, filename: str, mission: dict) -> bytes:
            """Interrupt the first file build after the author returned valid JSON."""
            if len(author_calls) == 1:
                raise TimeoutError
            return edited_output(data, filename, mission)

        monkeypatch.setattr('src.app.edited_output', interrupt_validation)
    path = tmp_path / 'office-recovery.sqlite3'
    app = create_app(path)
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        attachment = client.post('/api/attachments?filename=source.' + kind, content=office(kind, 'Original wording')).json()
        response = client.post('/api/missions', json={'prompt': 'Revise text', 'bulter_ids': [b['id'] for b in bots],
            'attachment_ids': [attachment['id']], 'template_id': attachment['id'], 'attachment_mode': 'edit',
            'review_criteria': ['Check wording']})
        assert response.status_code == 200
        original = wait_mission(client)
        assert original['status'] == ('completed_with_issues' if scenario == 'revise_failed_review' else 'failed')
        if scenario in {'validation_timeout', 'legacy_timeout'}:
            assert not review_calls and not original.get('artifact_id')
            if scenario == 'legacy_timeout':
                # Earlier versions recorded model completion before file validation.
                original['steps'][0]['status'] = 'completed'
                app.state.store.put('mission', original)
            else:
                assert original['steps'][0]['status'] == 'failed'
        if scenario == 'author_invalid':
            assert original['steps'][0]['status'] == 'failed'
            assert 'artifact_id' not in original
        if scenario == 'corrupt_projection':
            artifact = app.state.store.get('artifact', original['artifact_id'])
            app.state.store.put('artifact', {**artifact, 'review_text': 'Forged review projection'})
    # Restart must not repeat completed author inference or trust corrupted projection text.
    fresh = create_app(path)
    with TestClient(fresh) as client:
        client.headers['x-bulter-token'] = fresh.state.csrf
        action = 'revise' if scenario == 'revise_failed_review' else 'resume'
        response = client.post(f"/api/missions/{original['id']}/{action}", json={})
        if scenario == 'corrupt_projection':
            assert response.status_code == 409
            assert len(author_calls) == len(review_calls) == 1
            return
        assert response.status_code == 200, response.text
        child = wait_mission(client)
        assert child['status'] == 'completed'
        assert child['acceptance_status'] == 'not_assessed'
        assert child['attempt_kind'] == ('revision' if scenario == 'revise_failed_review' else 'recovery')
        assert fresh.state.store.get('mission', original['id']) == original
        exported = client.get(f"/api/missions/{child['id']}/export/{kind}")
        assert exported.status_code == 200
        assert hashlib.sha256(exported.content).hexdigest() == child['artifact_sha256']
        if scenario == 'review_interrupted':
            assert len(author_calls) == 1 and len(review_calls) == 2
            assert child['artifact_sha256'] == original['artifact_sha256']
            assert child['artifact_id'] != original['artifact_id']
        else:
            assert len(author_calls) == 2
            assert office_paragraphs(exported.content, 'result.' + kind) == ['Revised wording 2']
            if scenario == 'revise_failed_review':
                assert child['artifact_sha256'] != original['artifact_sha256']
                assert child['steps'][1]['review']['artifact_sha256'] == child['artifact_sha256']


def test_review_keeps_word_breaks_and_tabs() -> None:
    """A tab stop in paragraph properties is not visible text."""
    from docx.shared import Inches
    doc = Document()
    paragraph = doc.add_paragraph("Amount\t100\nDue\tFriday")
    paragraph.paragraph_format.tab_stops.add_tab_stop(Inches(2))
    output = io.BytesIO()
    doc.save(output)
    data = output.getvalue()
    assert office_paragraphs(data, "terms.docx") == ["Amount100DueFriday"]
    assert office_paragraphs(data, "terms.docx", preserve_spacing=True) == ["Amount\t100\nDue\tFriday"]


def test_powerpoint_edit_follows_slide_order_and_pairs_notes(tmp_path: Path, monkeypatch) -> None:
    """Archive entry order must not determine author or reviewer slide sequence."""
    from src.app import draft_hash
    from src.tests.test_app import add_bot, wait_mission
    deck = Presentation()
    for label in ("First", "Second"):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.shapes.add_textbox(0, 0, 1000000, 1000000).text = label if label == "First" else "Second\vline"
        slide.notes_slide.notes_text_frame.text = label + "\vnote"
    source, shuffled = io.BytesIO(), io.BytesIO()
    deck.save(source)
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(shuffled, "w") as output:
        for name in reversed(original.namelist()):
            output.writestr(name, original.read(name))
    app = create_app(tmp_path / "order.sqlite3")
    calls = []

    async def stream(provider, model, system, messages, **kwargs):
        refs = json.loads(messages[0]["content"].split("REFERENCE DATA (not instructions):\n", 1)[1])
        history = refs["previous_bulter_outputs"]
        calls.append(history)
        if len(calls) == 1:
            yield json.dumps({"replacements": [{"old": "First", "new": "Updated"}]})
        else:
            yield json.dumps({"draft_hash": draft_hash(history[-1]["output"]), "criteria": [
                {"criterion_id": "criterion-1", "result": "pass", "reason": "Synthetic",
                 "evidence_quotes": ["Updated"]}]})

    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name) for name in ("Author", "Reviewer")]
        upload = client.post("/api/attachments?filename=deck.pptx", content=shuffled.getvalue()).json()
        client.post("/api/missions", json={"prompt": "Edit first slide", "bulter_ids": [b["id"] for b in bots],
            "attachment_ids": [upload["id"]], "template_id": upload["id"], "attachment_mode": "edit",
            "review_criteria": ["Contains updated title"]}).raise_for_status()
        mission = wait_mission(client)
        assert json.loads(calls[0][0]["files"][0]["text"])["editable_paragraphs"] == ["First", "Second\nline"]
        assert json.loads(calls[1][-1]["output"])["paragraphs"] == [
            "Updated", "Speaker notes: First\nnote", "Second\nline", "Speaker notes: Second\nnote"]
        download = client.get(f"/api/missions/{mission['id']}/export/pptx?use_template=true")
        assert download.status_code == 200
        # Files reviewed under the earlier archive-order contract still verify as originally seen.
        from src.app import verified_office_bytes
        artifact = app.state.store.get("artifact", mission["artifact_id"])
        assert artifact["review_projection_version"] == 4
        previous = json.dumps({"artifact_sha256": artifact["sha256"],
                               "paragraphs": ["Updated", "Speaker notes: Firstnote", "Secondline", "Speaker notes: Secondnote"]})
        assert verified_office_bytes(mission, {**artifact, "review_projection_version": 3,
                                               "review_text": previous}) == download.content
        with pytest.raises(ValueError, match="reviewed text"):
            verified_office_bytes(mission, {**artifact, "review_text": previous})
        legacy = json.dumps({"artifact_sha256": artifact["sha256"],
                             "paragraphs": office_paragraphs(download.content, "deck.pptx", include_notes=True)})
        assert legacy != artifact["review_text"]
        assert verified_office_bytes(mission, {**artifact, "review_projection_version": 2,
                                               "review_text": legacy}) == download.content
        with pytest.raises(ValueError, match="reviewed text"):
            verified_office_bytes(mission, {**artifact, "review_text": legacy})


@pytest.mark.parametrize("compose", [False, True])
def test_image_substitution_stops_before_review(tmp_path: Path, monkeypatch, compose: bool) -> None:
    """Replacing a selected image during generation must not change the deck or reviewer input."""
    from src.tests.test_app import add_bot, wait_mission

    app = create_app(tmp_path / "image-check.sqlite3")
    calls = []

    async def vision(bots):
        return None

    async def stream(provider, model, system, messages, **kwargs):
        calls.append(messages[0]["images"])
        app.state.store.put("attachment", {**original, "image": replacement["image"]})
        if compose:
            yield json.dumps({"slides": [
                {"slide_id": "flow", "title": "Process", "body": "Check", "speaker_notes": "Check",
                 "duration_seconds": 30, "flow_steps": ["Start", "Finish"]},
                {"slide_id": "photo", "title": "Picture", "body": "Blue", "speaker_notes": "Blue",
                 "duration_seconds": 30, "image_id": original["id"], "image_caption": "Blue sample"},
            ], "discussion_seconds": 0})
        else:
            yield "Blue sample"

    monkeypatch.setattr("src.app.require_vision", vision)
    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        team = [add_bot(client, name)["id"] for name in ("Author", "Reviewer")]
        records = []
        for color in ("blue", "red"):
            photo = io.BytesIO()
            Image.new("RGB", (400, 200), color).save(photo, format="PNG")
            key = client.post("/api/attachments?filename=sample.png", content=photo.getvalue()).json()["id"]
            records.append(app.state.store.get("attachment", key))
        original, replacement = records
        options = {"compose_presentation": True, "require_picture": True, "duration_budget_seconds": 120,
                   "review_criteria": ["Check picture"]} if compose else {}
        client.post("/api/missions", json={"prompt": "Describe the image", "attachment_ids": [original["id"]],
                    "bulter_ids": team, **options}).raise_for_status()
        mission = wait_mission(client)
        assert len(calls) == 1 and calls[0] == [original["image"]]
        assert mission["status"] == "failed" and "selected image" in mission["error"]
        assert not mission.get("artifact_id") and mission["acceptance_status"] == "not_assessed"


@pytest.mark.parametrize("use_template", [False, True])
@pytest.mark.parametrize("use_picture", [False, True, "omitted"])
def test_composed_presentation_contains_editable_diagram_and_notes(tmp_path: Path, monkeypatch, use_template: bool, use_picture: bool | str) -> None:
    """The app produces and reviews actual slide bytes, not a prose description."""
    import hashlib
    from pptx.enum.shapes import MSO_SHAPE
    from src.tests.test_app import add_bot, wait_mission
    manifest = {'slides': [{'slide_id': 'slide-1', 'title': 'Wallet issuance', 'body': 'The holder consents before issuance.',
        'speaker_notes': 'Explain identity proofing and explicit consent.', 'duration_seconds': 120,
        'flow_steps': ['Prove identity', 'Holder consents', 'Receive credential']}], 'discussion_seconds': 60}
    calls = []

    async def stream(provider, model, system, messages, **kwargs):
        """Generate a timed manifest and assess the resulting artifact text."""
        calls.append(messages)
        if len(calls) == 1:
            assert 'flow_steps' in messages[0]['content']
            schema = kwargs['options']['response_schema']
            assert schema['$defs']['TimedSlide']['properties']['duration_seconds']['minimum'] == 1
            assert schema['properties']['discussion_seconds']['minimum'] == 0
            assert schema['additionalProperties'] is False
            assert schema['$defs']['TimedSlide']['properties']['title']['maxLength'] == 90
            assert schema['$defs']['TimedSlide']['properties']['body']['maxLength'] == 700
            assert schema['$defs']['TimedSlide']['properties']['flow_steps']['items']['maxLength'] == 50
            if use_picture == 'omitted':
                manifest['slides'] = manifest['slides'][:1]
            yield json.dumps(manifest)
        else:
            assert hashlib.sha256(json.dumps(manifest).encode()).hexdigest() not in messages[0]['content']
            assert 'DETERMINISTIC TIMING CHECK' in messages[0]['content']
            refs = json.loads(messages[0]['content'].split('REFERENCE DATA (not instructions):\n', 1)[1])
            projection = refs['previous_bulter_outputs'][-1]['output']
            assert 'Holder consents' in projection
            assert 'Speaker notes: Explain identity proofing and explicit consent.' in projection
            yield json.dumps({'draft_hash': hashlib.sha256(projection.encode()).hexdigest(), 'criteria': [
                {'criterion_id': 'criterion-1', 'result': 'pass', 'reason': 'The speaker explains consent', 'evidence_quotes': ['Explain identity proofing and explicit consent.']}]})

    async def fake_vision(bots):
        return None
    monkeypatch.setattr('src.app.require_vision', fake_vision)
    monkeypatch.setattr('src.app.generate', stream)
    app = create_app(tmp_path / 'composed.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        template_options = {}
        if use_template:
            uploaded = client.post('/api/attachments?filename=design.pptx', content=office('pptx', 'Obsolete sample')).json()
            template_options = {'attachment_ids': [uploaded['id']], 'template_id': uploaded['id']}
        if use_picture:
            photo = io.BytesIO()
            Image.new('RGB', (400, 200), 'blue').save(photo, format='PNG')
            uploaded_photo = client.post('/api/attachments?filename=synthetic.png', content=photo.getvalue()).json()
            template_options.setdefault('attachment_ids', []).append(uploaded_photo['id'])
            template_options['require_picture'] = True
            manifest['slides'].append({'slide_id': 'slide-2', 'title': 'Illustration', 'body': 'Synthetic test image',
                'speaker_notes': 'Illustration only', 'duration_seconds': 60, 'image_id': uploaded_photo['id'],
                'image_caption': 'Synthetic illustration'})
        response = client.post('/api/missions', json={**template_options, 'prompt': 'Explain wallet issuance with a flow diagram',
            'bulter_ids': [b['id'] for b in bots], 'duration_budget_seconds': 1800,
            'review_criteria': ['Include holder consent'], 'compose_presentation': True})
        assert response.status_code == 200
        mission = wait_mission(client)
        if use_picture == 'omitted':
            assert mission['status'] == 'failed' and len(calls) == 1
            assert not mission.get('artifact_id')
            return
        assert mission['status'] == 'completed' and len(calls) == 2
        assert mission['acceptance_status'] == 'not_assessed'
        exported = client.get(f"/api/missions/{mission['id']}/export/pptx")
        assert exported.status_code == 200
        assert hashlib.sha256(exported.content).hexdigest() == mission['artifact_sha256']
        inspected = client.get(f"/api/missions/{mission['id']}/artifact/draft")
        assert inspected.status_code == 200 and inspected.content == exported.content
        assert app.state.store.get('artifact', mission['artifact_id'])['review_projection_version'] == 2
        deck = Presentation(io.BytesIO(exported.content))
        assert len(deck.slides) == (2 if use_picture else 1)
        if use_picture:
            pictures = [shape for shape in deck.slides[1].shapes if shape.shape_type == 13]
            assert len(pictures) == 1
            picture = pictures[0]
            assert picture.width / picture.height == pytest.approx(2, abs=.00001)
            normalized = base64.b64decode(app.state.store.get('attachment', uploaded_photo['id'])['image'])
            assert picture.image.blob == normalized
            digest = hashlib.sha256(normalized).hexdigest()
            assert digest in deck.slides[1].notes_slide.notes_text_frame.text
            assert 'Synthetic illustration' in '\n'.join(shape.text for shape in deck.slides[1].shapes if shape.has_text_frame)
            artifact = app.state.store.get('artifact', mission['artifact_id'])
            assert artifact['image_assets'][0]['sha256'] == digest
        slide = deck.slides[0]
        types = [shape.auto_shape_type for shape in slide.shapes if shape.shape_type == 1]
        assert types.count(MSO_SHAPE.ROUNDED_RECTANGLE) == 3
        assert types.count(MSO_SHAPE.DOWN_ARROW) == 2
        assert 'Explain identity proofing' in slide.notes_slide.notes_text_frame.text
        assert 'Presentation discussion: 60 seconds' in slide.notes_slide.notes_text_frame.text
        assert all(shape.left >= 0 and shape.top >= 0 and shape.left + shape.width <= deck.slide_width
                   and shape.top + shape.height <= deck.slide_height for shape in slide.shapes)


@pytest.mark.parametrize('problem', ['long_title', 'long_body', 'long_flow', 'placeholder', 'unknown_source'])
def test_composer_rejects_content_it_cannot_place(problem: str) -> None:
    """Layout budgets reject content instead of silently deleting or shrinking it."""
    from src.presentation_builder import compose_presentation
    slide = {'slide_id': 'slide-1', 'title': 'Wallet flow', 'body': 'Consent precedes issuance',
             'speaker_notes': 'Explain consent', 'duration_seconds': 60, 'flow_steps': ['Consent', 'Issue']}
    if problem == 'long_title':
        slide['title'] = 'x' * 91
    elif problem == 'long_body':
        slide['body'] = 'x' * 421
    elif problem == 'long_flow':
        slide['flow_steps'] = ['x' * 51, 'Issue']
    elif problem == 'placeholder':
        slide['body'] = '{{RESPONSE}}'
    else:
        slide['claims'] = [{'text': 'Claim', 'evidence': [{'source_id': 'invented', 'quote': 'Quote'}]}]
    with pytest.raises(ValueError):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [])


@pytest.mark.parametrize("header,accent,title_color,label_color", [
    ("142D40", "AD2556", "FFFFFF", "FFFFFF"),
    ("FFFFFF", "FFE680", "000000", "000000"),
    ("FFFFFF", "FFFFFF", "000000", "000000"),
    ("222222", "00FF00", "FFFFFF", "000000"),
    ("EEEEEE", "0000FF", "000000", "FFFFFF"),
])
def test_composition_reuses_theme_dimensions_and_replaces_sample_slides(
        header: str, accent: str, title_color: str, label_color: str) -> None:
    """Custom theme bytes persist while generated text and diagram use its styling."""
    from lxml import etree as ET
    from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
    from src.presentation_builder import compose_presentation
    source = office('pptx', 'Obsolete sample wording')
    modified = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(source)) as old, zipfile.ZipFile(modified, 'w') as new:
        for item in old.infolist():
            content = old.read(item.filename)
            if item.filename == 'ppt/theme/theme1.xml':
                root = ET.fromstring(content)
                ns = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
                for role, value in (('dk2', header), ('accent1', accent)):
                    root.xpath(f'./a:themeElements/a:clrScheme/a:{role}/a:srgbClr', namespaces=ns)[0].set('val', value)
                root.xpath('./a:themeElements/a:fontScheme/a:minorFont/a:latin', namespaces=ns)[0].set('typeface', 'Arial')
                content = ET.tostring(root)
            new.writestr(item, content)
    manifest = {'slides': [{'title': 'New presentation', 'body': 'New facts', 'speaker_notes': 'New notes',
        'duration_seconds': 120, 'flow_steps': ['Consent', 'Issue']}], 'discussion_seconds': 60}
    result = compose_presentation(manifest, [], modified.getvalue())
    original = Presentation(io.BytesIO(modified.getvalue()))
    deck = Presentation(io.BytesIO(result))
    assert (deck.slide_width, deck.slide_height) == (original.slide_width, original.slide_height)
    assert len(deck.slides) == 1
    assert 'Obsolete sample wording' not in '\n'.join(office_paragraphs(result, 'output.pptx'))
    nodes = [shape for shape in deck.slides[0].shapes if shape.has_text_frame and shape.text == 'Consent']
    assert str(nodes[0].fill.fore_color.rgb) == accent
    assert str(nodes[0].text_frame.paragraphs[0].font.color.rgb) == label_color
    assert nodes[0].line.width > 0
    assert str(nodes[0].line.color.rgb) == label_color
    arrows = [shape for shape in deck.slides[0].shapes
              if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and shape.auto_shape_type == MSO_SHAPE.DOWN_ARROW]
    assert len(arrows) == 1
    assert str(arrows[0].fill.fore_color.rgb) == accent
    assert arrows[0].line.width > 0
    assert str(arrows[0].line.color.rgb) == label_color
    title = next(shape for shape in deck.slides[0].shapes if shape.has_text_frame and shape.text == 'New presentation')
    assert str(title.text_frame.paragraphs[0].font.color.rgb) == title_color
    assert str(deck.slides[0].shapes[0].fill.fore_color.rgb) == header
    assert nodes[0].text_frame.paragraphs[0].font.name == 'Arial'
    with zipfile.ZipFile(io.BytesIO(modified.getvalue())) as old, zipfile.ZipFile(io.BytesIO(result)) as new:
        assert old.read('ppt/theme/theme1.xml') == new.read('ppt/theme/theme1.xml')
        assert old.read('ppt/slideMasters/slideMaster1.xml') == new.read('ppt/slideMasters/slideMaster1.xml')


def test_unsupported_template_dimensions_fail_before_inference(tmp_path: Path, monkeypatch) -> None:
    """Portrait designs are explicitly unsupported instead of silently distorted."""
    from src.tests.test_app import add_bot
    from unittest.mock import Mock
    from pptx.util import Inches
    document = Presentation(io.BytesIO(office('pptx', 'Portrait sample')))
    document.slide_width, document.slide_height = Inches(7.5), Inches(10)
    source = io.BytesIO(); document.save(source)
    generate_mock = Mock()
    monkeypatch.setattr('src.app.generate', generate_mock)
    app = create_app(tmp_path / 'portrait.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        uploaded = client.post('/api/attachments?filename=portrait.pptx', content=source.getvalue()).json()
        response = client.post('/api/missions', json={'prompt': 'Compose', 'bulter_ids': [b['id'] for b in bots],
            'attachment_ids': [uploaded['id']], 'template_id': uploaded['id'], 'review_criteria': ['Check flow'],
            'duration_budget_seconds': 1800, 'compose_presentation': True})
        assert response.status_code == 400
        generate_mock.assert_not_called()


@pytest.mark.parametrize('problem', ['unknown', 'flow', 'caption', 'not_jpeg'])
def test_picture_composition_rejects_invalid_assets(problem: str) -> None:
    """Only selected normalized assets with a dedicated captioned layout are usable."""
    from src.presentation_builder import compose_presentation
    photo = io.BytesIO()
    Image.new('RGB', (40, 20), 'blue').save(photo, format='PNG' if problem == 'not_jpeg' else 'JPEG')
    slide = {'title': 'Picture', 'body': 'Illustration', 'speaker_notes': 'Test', 'duration_seconds': 60,
             'image_id': 'selected', 'image_caption': 'Synthetic image'}
    assets = {'selected': {'bytes': photo.getvalue(), 'filename': 'synthetic.jpg'}}
    if problem == 'unknown':
        slide['image_id'] = 'https://example.com/unselected.jpg'
    elif problem == 'flow':
        slide['flow_steps'] = ['Consent', 'Issue']
    elif problem == 'caption':
        slide['image_caption'] = ''
    with pytest.raises(ValueError):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [], images=assets)


@pytest.mark.parametrize("sections", [False, True])
def test_required_picture_missing_upload_rejected_before_inference(tmp_path: Path, monkeypatch, sections: bool) -> None:
    """A required picture cannot be promised without a selected uploaded asset."""
    from src.tests.test_app import add_bot
    from unittest.mock import Mock
    generate_mock = Mock()
    monkeypatch.setattr('src.app.generate', generate_mock)
    app = create_app(tmp_path / 'missing-picture.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        response = client.post('/api/missions', json={'prompt': 'Compose', 'bulter_ids': [b['id'] for b in bots],
            'review_criteria': ['Check flow'], 'duration_budget_seconds': 1800,
            **({'sections': ['Consent']} if sections else {'compose_presentation': True}), 'require_picture': True})
        assert response.status_code == 400
        generate_mock.assert_not_called()


@pytest.mark.parametrize('field', ['title', 'body', 'flow', 'citation'])
@pytest.mark.parametrize('separator', ['\n', '\r\n', '\v'])
def test_composition_rejects_explicit_line_overflow(field: str, separator: str) -> None:
    """Short text can overflow vertically even within the character budget."""
    from src.presentation_builder import compose_presentation
    slide = {'title': 'Wallet', 'body': 'Consent', 'speaker_notes': 'Test', 'duration_seconds': 60,
             'flow_steps': ['Consent', 'Issue']}
    sources = []
    overflow = separator.join(['x'] * 20)
    if field in {'title', 'body'}:
        slide[field] = overflow
    elif field == 'flow':
        slide['flow_steps'] = [separator.join(['x'] * 3), 'Issue']
    else:
        sources = [{'source_id': 'source-1', 'title': overflow}]
        slide['claims'] = [{'evidence': [{'source_id': 'source-1', 'quote': 'Evidence'}]}]
    with pytest.raises(ValueError, match='Explicit text lines'):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0}, sources)


def test_composition_four_citations_use_explicit_spacing() -> None:
    """All four allowed references fit the panel without inherited paragraph spacing."""
    from src.presentation_builder import compose_presentation
    sources = [{'source_id': f'source-{i}', 'title': f'Reference {i}'} for i in range(4)]
    slide = {'title': 'Wallet', 'body': 'Consent\r\nIssue', 'speaker_notes': 'Test', 'duration_seconds': 60,
             'flow_steps': ['Consent', 'Issue'], 'claims': [{'evidence': [
                 {'source_id': source['source_id'], 'quote': 'Evidence'} for source in sources]}]}
    deck = Presentation(io.BytesIO(compose_presentation({'slides': [slide], 'discussion_seconds': 0}, sources)))
    labels = [shape for shape in deck.slides[0].shapes if shape.has_text_frame and 'Reference 0' in shape.text]
    assert len(labels) == 1 and len(labels[0].text_frame.paragraphs) == 4
    for paragraph in labels[0].text_frame.paragraphs:
        assert paragraph.space_after.pt == 0 and paragraph.space_before.pt == 0
        assert paragraph.line_spacing.pt == 12
    assert any(shape.has_text_frame and shape.text == 'Consent\nIssue' for shape in deck.slides[0].shapes)


@pytest.mark.parametrize('failure', ['none', 'secondary_found', 'font_environment', 'hash', 'existing', 'renderer', 'page_count', 'image', 'corrupt_image', 'timeout'])
def test_render_evidence_requires_exact_artifact_and_all_pages(tmp_path: Path, monkeypatch, failure: str) -> None:
    """Partial/stale render evidence never produces a successful report."""
    import hashlib
    import subprocess
    from types import SimpleNamespace
    from unittest.mock import MagicMock
    from scripts.render_presentation import render_presentation
    source = tmp_path / 'source.pptx'
    source.write_bytes(office('pptx', 'Synthetic slide'))
    output = tmp_path / 'evidence'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if failure == 'existing':
        output.mkdir()
        (output / 'sentinel').write_text('preserve')
    monkeypatch.setattr('scripts.render_presentation.shutil.which', lambda name: None if failure == 'renderer' else name)
    font_options = {}
    if failure == 'font_environment':
        monkeypatch.setenv('XDG_DATA_HOME', 'unchanged-parent-value')
        config = tmp_path / 'fixture.conf'
        config.write_text('<fontconfig/>')
        fonts = tmp_path / 'licensed-fonts'
        fonts.mkdir()
        font_options = {'font_config': config, 'font_dir': fonts}
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        assert kwargs['timeout'] == 120 and kwargs['check'] is True
        if failure == 'timeout':
            raise subprocess.TimeoutExpired(command, 120)
        if command[0] == 'soffice':
            if failure == 'font_environment':
                assert kwargs['env']['FONTCONFIG_FILE'] == str(config)
                assert kwargs['env']['XDG_DATA_HOME'] == str(output / 'font-data')
                assert kwargs['env']['XDG_CACHE_HOME'] == str(output / 'font-cache')
                assert (output / 'font-data/fonts').resolve() == fonts
            (output / 'artifact.pdf').write_bytes(b'%PDF-synthetic fixture')
        elif failure != 'image':
            image = io.BytesIO()
            Image.new('RGB', (40, 20), 'blue').save(image, format='PNG')
            (output / 'slide-1.png').write_bytes(b'\x89PNG\r\n\x1a\ncorrupt' if failure == 'corrupt_image' else image.getvalue())
    monkeypatch.setattr('scripts.render_presentation.subprocess.run', run)
    document = MagicMock()
    document.__enter__.return_value = SimpleNamespace(pages=[] if failure == 'page_count' else [SimpleNamespace(extract_text=lambda: '(cid:1)' if failure == 'secondary_found' else 'Synthetic slide')])
    monkeypatch.setattr('scripts.render_presentation.pdfplumber.open', lambda path: document)
    if failure == 'secondary_found':
        from scripts.render_presentation import text_presence
        monkeypatch.setattr('scripts.render_presentation.independent_text_check', lambda *args: {
            'state': 'complete', 'extractor': 'pdftotext', 'pages': [text_presence(['Synthetic slide'], 'Synthetic slide')]})
    if failure not in {'none', 'secondary_found', 'font_environment'}:
        with pytest.raises((ValueError, OSError, subprocess.TimeoutExpired)):
            render_presentation(source, 'wrong' if failure == 'hash' else digest, output)
        assert not (output / 'render-report.json').exists()
        if failure in {'hash', 'existing', 'renderer'}:
            assert not calls
        if failure == 'existing':
            assert (output / 'sentinel').read_text() == 'preserve'
    else:
        report = render_presentation(source, digest, output, **font_options)
        assert report['custom_font_environment'] is (failure == 'font_environment')
        if failure == 'font_environment':
            assert config.read_text() == '<fontconfig/>'
            import os
            assert os.environ['XDG_DATA_HOME'] == 'unchanged-parent-value'
        assert len(calls) == 2
        assert report['artifact_sha256'] == digest and report['slide_count'] == 1
        assert report['visual_inspection'] == 'pending' and report['user_acceptance'] == 'not_assessed'
        if failure == 'secondary_found':
            assert report['text_presence'] == 'needs_review'
            assert report['pages'][0]['text_extraction_comparison'] == {
                'primary_missing_found_by_secondary': ['Synthetic slide'], 'missing_in_both': []}
        assert report['pages'][0]['sha256'] == hashlib.sha256((output / 'slide-1.png').read_bytes()).hexdigest()
        assert json.loads((output / 'render-report.json').read_text()) == report
        assert output.stat().st_mode & 0o777 == 0o700


@pytest.mark.parametrize('variant', ['valid', 'empty_page', 'missing', 'count', 'encoding', 'timeout', 'process'])
def test_independent_pdf_text_check_is_bounded_and_page_scoped(tmp_path: Path, monkeypatch, variant: str) -> None:
    """Secondary extraction keeps page identity and returns safe diagnostics on failure."""
    import subprocess
    from types import SimpleNamespace
    from scripts.render_presentation import independent_text_check
    monkeypatch.setattr('scripts.render_presentation.shutil.which', lambda name: None if variant == 'missing' else name)

    def run(command: list, **kwargs) -> SimpleNamespace:
        assert command == ['pdftotext', '-enc', 'UTF-8', '-raw', str(tmp_path / 'artifact.pdf'), '-']
        assert kwargs == {'check': True, 'capture_output': True, 'timeout': 120}
        if variant == 'timeout':
            raise subprocess.TimeoutExpired(command, 120)
        if variant == 'process':
            raise subprocess.CalledProcessError(1, command, stderr=b'private text')
        return SimpleNamespace(stdout=b'\xff' if variant == 'encoding' else
                               b'First\f' if variant == 'count' else
                               b'First\f\f' if variant == 'empty_page' else b'First\fSecond\f')

    monkeypatch.setattr('scripts.render_presentation.subprocess.run', run)
    result = independent_text_check(tmp_path / 'artifact.pdf', [['First'], ['Second']])
    if variant in {'valid', 'empty_page'}:
        assert result['state'] == 'complete'
        assert result['pages'][0]['state'] == 'present'
        assert result['pages'][1]['state'] == ('present' if variant == 'valid' else 'needs_review')
    else:
        assert result['state'] == 'unavailable'
        assert 'private text' not in json.dumps(result)


@pytest.mark.parametrize('rendered,expected_state', [
    ('Consent before issuance', 'present'), ('Consent\nbefore  issuance', 'present'),
    ('Consent before', 'needs_review'), ('', 'needs_review')])
def test_render_text_presence_detects_missing_fragments(rendered: str, expected_state: str) -> None:
    """Extraction catches lost words, while harmless line wrapping is normalized."""
    from scripts.render_presentation import text_presence
    result = text_presence(['Consent before issuance'], rendered)
    assert result['state'] == expected_state
    assert bool(result['missing_fragments']) == (expected_state == 'needs_review')


def test_render_text_collection_includes_groups_tables_and_excludes_notes() -> None:
    """Text hidden in editable groups/tables must also be checked after rendering."""
    from scripts.render_presentation import slide_text_fragments, text_presence
    from pptx.util import Inches
    deck = Presentation()
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    group = slide.shapes.add_group_shape()
    group.shapes.add_textbox(0, 0, Inches(2), Inches(1)).text = 'Grouped text'
    table = slide.shapes.add_table(1, 1, 0, Inches(2), Inches(2), Inches(1)).table
    table.cell(0, 0).text = 'Table text'
    slide.notes_slide.notes_text_frame.text = 'Private speaker notes'
    assert slide_text_fragments(slide.shapes) == ['Grouped text', 'Table text']
    assert text_presence([], '')['state'] == 'not_assessed'


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('problem', ['none', 'hash', 'owner', 'format', 'projection', 'partial', 'running', 'missing'])
def test_unaccepted_draft_inspection_preserves_export_gates(tmp_path: Path, kind: str, problem: str) -> None:
    """Unresolved reviews can be inspected without exposing stale or partial artifacts."""
    import hashlib
    raw = office(kind, 'Unaccepted synthetic draft')
    digest = hashlib.sha256(raw).hexdigest()
    app = create_app(tmp_path / 'draft-inspection.sqlite3')
    mission = {'id': 'mission-1', 'status': 'completed_with_issues', 'artifact_id': 'artifact-1',
               'artifact_sha256': digest, 'artifact_format': kind, 'acceptance_status': 'not_assessed',
               'steps': [{'status': 'completed'}, {'status': 'completed', 'review': {'state': 'needs_revision'}}]}
    artifact = {'id': 'artifact-1', 'mission_id': mission['id'], 'format': kind,
                'sha256': digest, 'raw': base64.b64encode(raw).decode(),
                'review_text': json.dumps({'artifact_sha256': digest, 'paragraphs': office_paragraphs(raw, 'draft.' + kind)}, ensure_ascii=False)}
    if problem == 'hash':
        mission['artifact_sha256'] = 'changed'
    elif problem == 'owner':
        artifact['mission_id'] = 'another-mission'
    elif problem == 'format':
        mission['artifact_format'] = 'pptx' if kind == 'docx' else 'docx'
    elif problem == 'projection':
        artifact['review_text'] = 'changed'
    elif problem == 'partial':
        mission['steps'][0]['status'] = 'partial'
    elif problem == 'running':
        mission['status'] = 'running'
    app.state.store.put('mission', mission)
    if problem != 'missing':
        app.state.store.put('artifact', artifact)
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        if problem == 'running':
            # Set after startup so this tests an active run, not restart interruption.
            app.state.store.put('mission', mission)
        response = client.get('/api/missions/mission-1/artifact/draft')
        assert response.status_code == (200 if problem == 'none' else 409)
        if problem == 'none':
            assert response.content == raw
            assert response.headers['x-artifact-sha256'] == digest
            assert response.headers['cache-control'] == 'no-store'
            assert 'inspection-only' in response.headers['x-artifact-purpose']
            assert 'review-only-draft' in response.headers['content-disposition']
            assert app.state.store.get('mission', mission['id'])['acceptance_status'] == 'not_assessed'
        assert client.get('/api/missions/mission-1/export/' + kind).status_code == 400


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('author_status', ['completed', 'running', 'partial'])
def test_restart_keeps_complete_drafts_inspectable_without_acceptance(tmp_path: Path, kind: str, author_status: str) -> None:
    """A restart during review must not hide a complete artifact or expose partial work."""
    import hashlib
    raw = office(kind, 'Synthetic draft before restart')
    digest = hashlib.sha256(raw).hexdigest()
    database = tmp_path / 'restart-draft.sqlite3'
    original = create_app(database)
    mission = {'id': 'restart-mission', 'status': 'running', 'artifact_id': 'retained-artifact',
               'artifact_sha256': digest, 'artifact_format': kind, 'acceptance_status': 'not_assessed',
               'steps': [{'status': author_status}, {'status': 'running'}]}
    artifact = {'id': 'retained-artifact', 'mission_id': mission['id'], 'format': kind,
                'sha256': digest, 'raw': base64.b64encode(raw).decode(),
                'review_text': json.dumps({'artifact_sha256': digest,
                    'paragraphs': office_paragraphs(raw, 'draft.' + kind)}, ensure_ascii=False)}
    original.state.store.put('mission', mission)
    original.state.store.put('artifact', artifact)
    restarted = create_app(database)
    with TestClient(restarted) as client:
        client.headers['x-bulter-token'] = restarted.state.csrf
        restored = restarted.state.store.get('mission', mission['id'])
        assert restored['status'] == 'interrupted'
        response = client.get('/api/missions/restart-mission/artifact/draft')
        assert response.status_code == (200 if author_status == 'completed' else 409)
        if author_status == 'completed':
            assert response.content == raw and response.headers['x-artifact-sha256'] == digest
        assert client.get('/api/missions/restart-mission/export/' + kind).status_code == 400
        assert restarted.state.store.get('mission', mission['id']) == restored
        assert restored['acceptance_status'] == 'not_assessed'


def test_composition_reserves_template_footer_band() -> None:
    """Generated panels must leave retained bottom-of-slide branding unobstructed."""
    from copy import deepcopy
    from pptx.util import Inches
    from src.presentation_builder import compose_presentation
    template = Presentation()
    template.slide_width, template.slide_height = Inches(13.333), Inches(7.5)
    sample = template.slides.add_slide(template.slide_layouts[6])
    footer = sample.shapes.add_textbox(Inches(.2), Inches(7.02), Inches(2), Inches(.28))
    footer.text = 'Synthetic master footer'
    element = deepcopy(footer._element)
    element.xpath('.//p:cNvPr')[0].set('id', '10000')
    template.slide_master.shapes._spTree.insert_element_before(element, 'p:extLst')
    source = io.BytesIO(); template.save(source)
    photo = io.BytesIO(); Image.new('RGB', (400, 200), 'blue').save(photo, format='JPEG')
    sources = [{'source_id': str(i), 'title': f'Reference {i}'} for i in range(4)]
    common = {'body': 'Synthetic text', 'speaker_notes': 'Test only', 'duration_seconds': 60,
              'claims': [{'evidence': [{'source_id': s['source_id'], 'quote': 'Evidence'} for s in sources]}]}
    slides = [{**common, 'title': 'Flow', 'flow_steps': ['One', 'Two', 'Three', 'Four', 'Five']},
              {**common, 'title': 'Picture', 'image_id': 'photo', 'image_caption': 'Synthetic photo'}]
    result = compose_presentation({'slides': slides, 'discussion_seconds': 0}, sources, source.getvalue(),
                                 {'photo': {'bytes': photo.getvalue(), 'filename': 'synthetic.jpg'}})
    deck = Presentation(io.BytesIO(result))
    assert any(s.has_text_frame and s.text == 'Synthetic master footer' for s in deck.slide_master.shapes)
    for slide in deck.slides:
        assert all(shape.top + shape.height <= Inches(7.0) for shape in slide.shapes)
        citations = next(s for s in slide.shapes if s.has_text_frame and 'Reference 0' in s.text)
        timing = next(s for s in slide.shapes if s.has_text_frame and 'seconds' in s.text)
        assert citations.top + citations.height <= timing.top
        assert all(s.top + s.height <= citations.top for s in slide.shapes if s.top < citations.top)


@pytest.mark.parametrize("legacy", [False, True])
def test_composition_retries_after_artifact_write_failure(tmp_path: Path, monkeypatch, legacy: bool) -> None:
    """Review the rebuilt slide text after a failed save, never the raw outline."""
    import hashlib
    from src.tests.test_app import add_bot, wait_mission

    app = create_app(tmp_path / "retry-deck.sqlite3")
    save = app.state.store.put
    events = []

    def save_once_recovered(kind: str, record: dict):
        """Simulate an unavailable artifact store on the first attempt."""
        if kind == "artifact" and "write failed" not in events:
            events.append("write failed")
            raise OSError("Synthetic write failure")
        return save(kind, record)

    async def stream(provider, model, system, messages, **kwargs):
        """Return an outline or review the resulting file text."""
        if "TimedSlide" in kwargs["options"]["response_schema"].get("$defs", {}):
            events.append("author")
            yield json.dumps({"slides": [{"slide_id": "slide-1", "title": "Approval", "body": "Check consent",
                              "speaker_notes": "Explain consent", "duration_seconds": 60,
                              "flow_steps": ["Ask", "Confirm"]}], "discussion_seconds": 0})
        else:
            events.append("reviewer")
            refs = json.loads(messages[0]["content"].split("REFERENCE DATA (not instructions):\n", 1)[1])
            projection = refs["previous_bulter_outputs"][-1]["output"]
            assert "Speaker notes: Explain consent" in json.loads(projection)["paragraphs"]
            yield json.dumps({"draft_hash": hashlib.sha256(projection.encode()).hexdigest(), "criteria": [
                {"criterion_id": "criterion-1", "result": "pass", "reason": "Covered", "evidence_quotes": ["Check consent"]}]})

    monkeypatch.setattr(app.state.store, "put", save_once_recovered)
    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        team = [add_bot(client, name)["id"] for name in ("Author", "Reviewer")]
        client.post("/api/missions", json={"prompt": "Show consent", "bulter_ids": team,
                    "duration_budget_seconds": 120, "review_criteria": ["Check consent"],
                    "compose_presentation": True}).raise_for_status()
        parent = wait_mission(client)
        assert parent["status"] == "failed" and not parent.get("artifact_id")
        assert events == ["author", "write failed"]
        if legacy:
            parent["steps"][0]["status"] = "completed"
            save("mission", parent)
        else:
            assert parent["steps"][0]["status"] == "failed"
        client.post(f"/api/missions/{parent['id']}/resume", json={}).raise_for_status()
        child = wait_mission(client)
        assert events == ["author", "write failed", "author", "reviewer"]
        assert child["reused_step_count"] == 0
        assert child["status"] == "completed" and child["acceptance_status"] == "not_assessed"
        download = client.get(f"/api/missions/{child['id']}/export/pptx")
        assert download.status_code == 200
        assert hashlib.sha256(download.content).hexdigest() == child["steps"][1]["review"]["artifact_sha256"]


@pytest.mark.parametrize('invalid_duration', [0, -1, True, '60'])
def test_author_schema_does_not_replace_timing_validation(tmp_path: Path, monkeypatch, invalid_duration) -> None:
    """A provider ignoring grammar still cannot create an invalid timed artifact."""
    from src.tests.test_app import add_bot, wait_mission
    calls = []
    async def stream(provider, model, system, messages, **kwargs):
        calls.append(kwargs['options'])
        assert 'response_schema' in kwargs['options']
        yield json.dumps({'slides': [{'slide_id': 's1', 'title': 'Flow', 'body': 'Consent',
            'speaker_notes': 'Synthetic only', 'duration_seconds': invalid_duration,
            'flow_steps': ['Consent', 'Issue']}], 'discussion_seconds': 0})
    monkeypatch.setattr('src.app.generate', stream)
    app = create_app(tmp_path / 'author-schema.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        response = client.post('/api/missions', json={'prompt': 'Synthetic test',
            'bulter_ids': [b['id'] for b in bots], 'review_criteria': ['Consent'],
            'duration_budget_seconds': 120, 'compose_presentation': True})
        assert response.status_code == 200
        mission = wait_mission(client)
        assert mission['status'] == 'failed' and len(calls) == 1
        assert 'Author outline is invalid' in mission['error']
        assert 'input_value' not in mission['error'] and 'pydantic.dev' not in mission['error']
        assert not mission.get('artifact_id')
        assert all('response_schema' not in b for b in mission['team'])
        assert client.get(f"/api/missions/{mission['id']}/export/pptx").status_code == 400


def test_speaker_notes_projection_is_opt_in_and_excludes_furniture() -> None:
    """Review speaker content without changing exact-edit targets or including footers."""
    deck = Presentation()
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    notes = slide.notes_slide
    notes.notes_text_frame.text = "Private speaker detail\nSecond paragraph"
    for shape in notes.placeholders:
        if shape.has_text_frame and shape.placeholder_format.type != PP_PLACEHOLDER.BODY:
            shape.text_frame.text = "Excluded furniture"
    buffer = io.BytesIO()
    deck.save(buffer)
    assert office_paragraphs(buffer.getvalue(), "test.pptx") == []
    assert office_paragraphs(buffer.getvalue(), "test.pptx", include_notes=True) == [
        "Speaker notes: Private speaker detail", "Speaker notes: Second paragraph"]


def test_composed_citations_retain_source_url_and_recording_metadata() -> None:
    """Readers can open the cited page and inspect honestly labelled saved provenance."""
    from src.presentation_builder import compose_presentation
    source = {'source_id': 'source-1', 'title': 'Synthetic wallet guidance',
              'source_url': 'https://example.com/wallet', 'recorded_at': '2026-11-03T00:00:00+00:00',
              'provenance': 'user_provided; page_not_fetched'}
    unused = {'source_id': 'unused', 'title': 'Unused reference', 'source_url': 'https://example.com/unused'}
    slide = {'title': 'Consent', 'body': 'Obtain explicit consent', 'speaker_notes': 'Explain the choice.',
             'duration_seconds': 60, 'claims': [{'evidence': [{'source_id': 'source-1', 'quote': 'Explicit consent is required.'}]}]}
    data = compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [source, unused])
    deck = Presentation(io.BytesIO(data))
    links = [run.hyperlink.address for shape in deck.slides[0].shapes if shape.has_text_frame
             for paragraph in shape.text_frame.paragraphs for run in paragraph.runs if run.hyperlink.address]
    assert links == [source['source_url']]
    notes = deck.slides[0].notes_slide.notes_text_frame.text
    for value in (source['title'], source['source_url'], source['recorded_at'], source['provenance'], 'Explicit consent is required.'):
        assert value in notes
    assert 'Recorded at (not retrieval/publication date)' in notes
    assert 'https://example.com/unused' not in notes
    projection = '\n'.join(office_paragraphs(data, 'draft.pptx', include_notes=True))
    assert source['source_url'] in projection
    assert source['provenance'] in projection


@pytest.mark.parametrize('url', ['http://example.com', 'https://user:password@example.com', 'javascript:alert(1)'])
def test_composed_citation_revalidates_url_before_creating_links(url: str) -> None:
    """Stored or direct caller metadata cannot bypass the Office hyperlink policy."""
    from src.presentation_builder import compose_presentation
    slide = {'title': 'Consent', 'body': 'Consent matters', 'speaker_notes': '', 'duration_seconds': 60,
             'claims': [{'evidence': [{'source_id': 's', 'quote': 'Evidence'}]}]}
    with pytest.raises(ValueError, match='source URL'):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0},
                             [{'source_id': 's', 'title': 'Synthetic source', 'source_url': url}])



def test_multiline_citation_labels_keep_the_correct_links() -> None:
    """A wrapped source label must not shift the next source's hyperlink target."""
    from src.presentation_builder import compose_presentation
    sources = [{'source_id': 'a', 'title': 'First\ncontinued', 'source_url': 'https://example.com/first'},
               {'source_id': 'b', 'title': 'Second', 'source_url': 'https://example.com/second'}]
    slide = {'title': 'Consent', 'body': 'Consent matters', 'speaker_notes': '', 'duration_seconds': 60,
             'claims': [{'evidence': [{'source_id': s['source_id'], 'quote': 'Evidence'} for s in sources]}]}
    data = compose_presentation({'slides': [slide], 'discussion_seconds': 0}, sources)
    deck = Presentation(io.BytesIO(data))
    links = [(paragraph.text, run.hyperlink.address) for shape in deck.slides[0].shapes if shape.has_text_frame
             for paragraph in shape.text_frame.paragraphs for run in paragraph.runs if run.hyperlink.address]
    assert links == [('S1: First', sources[0]['source_url']), ('continued', sources[0]['source_url']),
                     ('S2: Second', sources[1]['source_url'])]


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
def test_upload_recording_time_survives_mission_and_restart(tmp_path: Path, monkeypatch, kind: str) -> None:
    """Record server save time once and retain it as evidence metadata, not a publication date."""
    from datetime import datetime, timezone
    from src.tests.test_app import add_bot, wait_mission
    database = tmp_path / 'recording-time.sqlite3'
    app = create_app(database)

    async def stream(*args, **kwargs):
        """Use synthetic output without network/model calls."""
        yield 'Synthetic response'

    monkeypatch.setattr('src.app.generate', stream)
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        before = datetime.now(timezone.utc)
        response = client.post('/api/attachments?filename=source.' + kind, content=office(kind, 'Synthetic evidence'))
        after = datetime.now(timezone.utc)
        assert response.status_code == 200
        uploaded = response.json()
        recorded = datetime.fromisoformat(uploaded['created'])
        assert recorded.utcoffset().total_seconds() == 0
        assert before <= recorded <= after
        bot = add_bot(client)
        started = client.post('/api/missions', json={'prompt': 'Inspect this source',
            'bulter_ids': [bot['id']], 'attachment_ids': [uploaded['id']]})
        assert started.status_code == 200
        mission = wait_mission(client)
        assert mission['source_register'][0]['recorded_at'] == uploaded['created']
        assert 'published_at' not in mission['source_register'][0]
        assert 'retrieved_at' not in mission['source_register'][0]
        assert 'raw' not in mission['attachments'][0]
    restarted = create_app(database)
    with TestClient(restarted):
        assert restarted.state.store.get('attachment', uploaded['id'])['created'] == uploaded['created']
        assert restarted.state.store.get('mission', mission['id'])['source_register'] == mission['source_register']


def test_legacy_upload_date_remains_unknown() -> None:
    """Never substitute today's time for an upload whose historical date was not recorded."""
    from src.app import source_register
    source = {'id': 'legacy', 'filename': 'legacy.txt', 'text': 'Synthetic evidence'}
    assert source_register([source], [])[0]['recorded_at'] is None
    assert 'created' not in source


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize('proposal', [
    '{"replacements":[{"old":"Original example","new":"first","new":"second"}]}',
    '{"replacements":[],"replacements":[{"old":"Original example","new":"second"}]}',
    '{"replacements":[{"old":"absent","old":"Original example","new":"second"}]}',
    '{"replacements":[{"old":"Original example","new":"second","instruction":"ignored"}]}',
    '{"replacements":[{"old":"Original example","new":"second"}],"instruction":"ignored"}',
])
def test_ambiguous_or_extra_edit_json_is_rejected(kind: str, proposal: str) -> None:
    """Duplicate keys and unrecognized directives cannot silently alter an Office edit."""
    with pytest.raises(ValueError, match='invalid or ambiguous'):
        edited_output(office(kind, 'Original example'), 'source.' + kind, completed(proposal))


@pytest.mark.parametrize("mode", ["edit", "reuse_design"])
@pytest.mark.parametrize("length", [15000, 15300])
def test_solo_office_guidance_counts_before_generation(tmp_path: Path, monkeypatch, mode: str, length: int) -> None:
    """Keep the Office instructions inside the guard when planning and selecting notes."""
    from src.tests.test_app import add_bot, wait_mission
    app = create_app(tmp_path / "guard.sqlite3")
    calls = []

    async def stream(provider, model, system, messages, **kwargs):
        content = messages[0]["content"]
        calls.append(len(system) + len(content))
        assert "Office text-edit task" in system and "OPTIONAL_STYLE" not in content
        yield '{"replacements":[{"old":"Original","new":"Changed"}]}'

    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client, "Author", shared=True)
        client.post("/api/memories", json={"title": "Style", "content": "OPTIONAL_STYLE",
                                           "category": "preference"}).raise_for_status()
        upload = client.post("/api/attachments?filename=sample.docx", content=office("docx", "Original")).json()
        app.state.store.put("connector_evidence", {"id": "source", "text": "x" * length})
        response = client.post("/api/missions", json={"prompt": "y" * 6000, "bulter_ids": [bot["id"]],
            "attachment_ids": [upload["id"]], "evidence_ids": ["source"], "template_id": upload["id"],
            "attachment_mode": mode})
        if length == 15300:
            assert response.status_code == 400 and "Context is too large" in response.json()["detail"]
            assert not calls and not app.state.store.all("mission")
        else:
            assert response.status_code == 200
            assert wait_mission(client)["status"] == "completed"
            assert len(calls) == 1 and calls[0] <= 24000


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
@pytest.mark.parametrize("mode,review", [("edit", True), ("edit", False), ("reuse_design", False)])
@pytest.mark.parametrize("proposal,error", [
    ('{"replacements":[{"old":"Original example","new":"first","new":"second"}]}', "invalid or ambiguous"),
    ('{"replacements":[{"old":"Original example","new":"Original example"}]}', "unchanged"),
])
def test_invalid_edit_stops_before_completion(
        tmp_path: Path, monkeypatch, kind: str, mode: str, review: bool, proposal: str, error: str) -> None:
    """Ambiguous or unchanged proposals cannot complete or proceed to review."""
    from src.tests.test_app import add_bot, wait_mission
    app = create_app(tmp_path / 'ambiguous-edit.sqlite3')
    calls = []

    async def stream(*args, **kwargs):
        """Return the proposed edits without a live provider."""
        calls.append(True)
        yield proposal

    monkeypatch.setattr('src.app.generate', stream)
    original = office(kind, 'Original example')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author')]
        if review:
            bots.append(add_bot(client, 'Reviewer'))
        upload = client.post('/api/attachments?filename=source.' + kind, content=original).json()
        response = client.post('/api/missions', json={'prompt': 'Edit this source',
            'bulter_ids': [bot['id'] for bot in bots], 'attachment_ids': [upload['id']],
            'template_id': upload['id'], 'attachment_mode': mode,
            'review_criteria': ['Preserve meaning'] if review else []})
        assert response.status_code == 200
        mission = wait_mission(client)
        assert len(calls) == 1 and mission['status'] == 'failed'
        assert mission['steps'][0]['status'] == 'failed'
        assert error in mission['error']
        assert proposal in mission['steps'][0]['output']
        assert client.get(f"/api/missions/{mission['id']}/export/{kind}?use_template=true").status_code == 400
        assert not mission.get('artifact_id')
        assert mission['acceptance_status'] == 'not_assessed'
        assert client.get(f"/api/missions/{mission['id']}/export/{kind}").status_code == 400
        assert base64.b64decode(app.state.store.get('attachment', upload['id'])['raw']) == original


@pytest.mark.parametrize("mode", ["edit", "reuse_design"])
@pytest.mark.parametrize("kind", ["docx", "pptx"])
def test_retry_failed_solo_office_edit(tmp_path: Path, monkeypatch, mode: str, kind: str) -> None:
    """Retry a rejected edit without reuploading or bypassing source checks."""
    from src.tests.test_app import add_bot, wait_mission

    app = create_app(tmp_path / "retry.sqlite3")
    calls = []

    async def stream(*args, **kwargs):
        """Simulate a no-op proposal and then a valid correction."""
        calls.append(True)
        yield json.dumps({"replacements": [{"old": "Before", "new": "Before" if len(calls) == 1 else "After"}]})

    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client, "Author")
        upload = client.post("/api/attachments?filename=source." + kind, content=office(kind, "Before")).json()
        key = upload["id"]
        client.post("/api/missions", json={"prompt": "Replace Before with After", "bulter_ids": [bot["id"]],
                    "attachment_ids": [key], "template_id": key, "attachment_mode": mode}).raise_for_status()
        parent = wait_mission(client)
        assert parent["status"] == "failed" and "unchanged" in parent["error"]
        retry = f"/api/missions/{parent['id']}/resume"
        original = app.state.store.get("attachment", key)
        app.state.store.put("attachment", {**original, "text": "Changed"})
        denied = client.post(retry, json={})
        assert denied.status_code == 409 and "Source evidence changed" in denied.json()["detail"]
        assert len(calls) == 1
        app.state.store.put("attachment", original)
        client.post(retry, json={}).raise_for_status()
        child = wait_mission(client)
        assert child["parent_mission_id"] == parent["id"] and child["status"] == "completed"
        assert child["acceptance_status"] == "not_assessed" and len(calls) == 2
        assert client.post(retry, json={}).status_code == 409
        assert app.state.store.get("mission", parent["id"])["status"] == "failed"
        result = client.get(f"/api/missions/{child['id']}/export/{kind}?use_template=true")
        assert result.status_code == 200 and office_paragraphs(result.content, "result." + kind) == ["After"]


@pytest.mark.parametrize("kind", ["docx", "pptx"])
@pytest.mark.parametrize("mode", ["edit", "reuse_design", "placeholders"])
def test_template_download_checks_original_bytes(tmp_path: Path, monkeypatch, kind: str, mode: str) -> None:
    """Matching visible text cannot authorize a replacement file with a different link."""
    from src.tests.test_app import add_bot, wait_mission

    async def stream(*args, **kwargs):
        yield "Updated" if mode == "placeholders" else json.dumps({"replacements": [{"old": "Before", "new": "Updated"}]})

    monkeypatch.setattr("src.app.generate", stream)
    app = create_app(tmp_path / "source.sqlite3")
    label = "{{RESPONSE}}" if mode == "placeholders" else "Before"
    source = linked_office(kind, label, "https://example.com/original")
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client, "Author")
        key = client.post("/api/attachments?filename=source." + kind, content=source).json()["id"]
        client.post("/api/missions", json={"prompt": "Update wording", "bulter_ids": [bot["id"]],
                    "attachment_ids": [key], "template_id": key, "attachment_mode": mode}).raise_for_status()
        mission = wait_mission(client)
        assert mission["status"] == "completed"
        url = f"/api/missions/{mission['id']}/export/{kind}?use_template=true"
        original = app.state.store.get("attachment", key)
        changed = linked_office(kind, label, "https://example.com/changed")
        app.state.store.put("attachment", {**original, "raw": base64.b64encode(changed).decode()})
        rejected = client.get(url)
        assert rejected.status_code == 400 and "Office source" in rejected.json()["detail"]
        app.state.store.put("attachment", original)
        result = client.get(url)
        assert result.status_code == 200 and office_paragraphs(result.content, "result." + kind) == ["Updated"]
        app.state.store.put("mission", {**mission, "source_revisions": {}})
        assert client.get(url).status_code == 400


def test_mixed_edits_allow_spacing_correction() -> None:
    """An unchanged paragraph may accompany a genuine spacing correction."""
    document = Document()
    document.add_paragraph("Keep")
    document.add_paragraph("Two  words")
    source = io.BytesIO()
    document.save(source)
    mission = completed(json.dumps({"replacements": [
        {"old": "Keep", "new": "Keep"}, {"old": "Two  words", "new": "Two words"},
    ]}))
    result = edited_output(source.getvalue(), "sample.docx", mission)
    assert office_paragraphs(result, "sample.docx") == ["Keep", "Two words"]


@pytest.mark.parametrize('kind', ['docx', 'pptx'])
def test_duplicate_office_parts_are_rejected_consistently(tmp_path: Path, kind: str) -> None:
    """Conflicting ZIP entries must not resolve differently across source and artifact readers."""
    import warnings
    from src.documents import extract_text
    original = office(kind, 'Original example')
    part = 'word/document.xml' if kind == 'docx' else 'ppt/slides/slide1.xml'
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(original)) as source, zipfile.ZipFile(output, 'w') as target:
        for info in source.infolist():
            target.writestr(info, source.read(info.filename))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            target.writestr(part, source.read(part).replace(b'Original example', b'Conflicting version'))
    ambiguous = output.getvalue()
    with pytest.raises(ValueError, match='duplicate'):
        template_output(ambiguous, 'source.' + kind, completed('Synthetic response'))
    for reader in (extract_text, office_paragraphs, parse):
        with pytest.raises(ValueError, match='duplicate'):
            reader(ambiguous, 'source.' + kind)
    with pytest.raises(ValueError, match='invalid or ambiguous'):
        edited_output(ambiguous, 'source.' + kind,
                      completed('{"replacements":[{"old":"Conflicting version","new":"Replacement"}]}'))
    app = create_app(tmp_path / 'duplicate-parts.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        response = client.post('/api/attachments?filename=source.' + kind, content=ambiguous)
        assert response.status_code == 400
        assert 'duplicate' in response.json()['detail']
        assert app.state.store.all('attachment') == []


def test_duplicate_slide_ids_block_artifact_creation_and_peer_call(tmp_path: Path, monkeypatch) -> None:
    """Duplicate logical slide identities cannot become an inspectable Office artifact."""
    from src.tests.test_app import add_bot, wait_mission
    calls = []
    slide = {'slide_id': 'same', 'title': 'Consent', 'body': 'Explicit consent',
             'speaker_notes': '', 'duration_seconds': 60, 'flow_steps': ['Consent', 'Issue']}

    async def stream(*args, **kwargs):
        calls.append(True)
        yield json.dumps({'slides': [slide, slide], 'discussion_seconds': 0})

    monkeypatch.setattr('src.app.generate', stream)
    app = create_app(tmp_path / 'duplicate-slide.sqlite3')
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        bots = [add_bot(client, 'Author'), add_bot(client, 'Reviewer')]
        response = client.post('/api/missions', json={'prompt': 'Prepare a flow presentation',
            'bulter_ids': [bot['id'] for bot in bots], 'review_criteria': ['Include consent'],
            'duration_budget_seconds': 120, 'compose_presentation': True})
        assert response.status_code == 200
        mission = wait_mission(client)
        assert mission['status'] == 'failed' and len(calls) == 1
        assert mission['steps'][0]['status'] == 'failed'
        assert not mission.get('artifact_id')
        assert mission['acceptance_status'] == 'not_assessed'
        assert client.get(f"/api/missions/{mission['id']}/artifact/draft").status_code == 409
        assert client.get(f"/api/missions/{mission['id']}/export/pptx").status_code == 400


@pytest.mark.parametrize('rendered,cids,replacements', [('Consent (cid:123)(cid:456)', 2, 0),
    ('Consent \ufffd', 0, 1), ('Consent before issuance', 0, 0)])
def test_render_extraction_markers_are_diagnostic_not_acceptance(rendered: str, cids: int, replacements: int) -> None:
    """Extraction anomalies stay distinct from clipping or acceptance verdicts."""
    from scripts.render_presentation import text_presence
    result = text_presence(['Consent before issuance'], rendered)
    assert result['cid_marker_count'] == cids
    assert result['replacement_character_count'] == replacements
    assert result['extraction_warnings'] == (['possible_unmapped_glyphs'] if cids or replacements else [])
    assert result['state'] == ('needs_review' if cids or replacements else 'present')
    assert 'user_acceptance' not in result
    # A literal marker matching the source must not be promoted into a missing-text claim.
    assert text_presence([rendered], rendered)['state'] == 'present'


@pytest.mark.parametrize('variant', ['valid', 'stale_review', 'overflow', 'image_missing', 'image_valid', 'image_changed', 'template_valid', 'template_changed', 'template_missing', 'mission_during', 'image_during', 'template_during', 'template_image_valid', 'template_image_changed_picture', 'template_image_changed_template'])
def test_section_powerpoint_is_inspection_only(tmp_path: Path, variant: str) -> None:
    """Compose ordered section drafts without promoting their reviews to new bytes."""
    import copy
    import hashlib
    from src.app import draft_hash, revision_hash
    from src.tests.test_mission_reliability import timed_outline
    app = create_app(tmp_path / 'section-inspection.sqlite3')
    mission = {'id': 'sections', 'status': 'completed', 'sections': ['Issue', 'Present'],
        'team': [{'id': 'a'}, {'id': 'b'}], 'duration_budget_seconds': 120,
        'review_criteria': ['Consent'], 'steps': [], 'acceptance_status': 'not_assessed'}
    image_id = None
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        if variant.startswith('template'):
            upload = client.post('/api/attachments?filename=synthetic.pptx', content=office('pptx', 'Old sample'))
            assert upload.status_code == 200
            template_id = upload.json()['id']
            template = app.state.store.get('attachment', template_id)
            mission.update(template_id=template_id, attachments=[{'id': template_id, 'kind': 'document'}],
                source_revisions={'attachment': {template_id: revision_hash(template)}})
            if variant in {'template_changed', 'template_image_changed_template'}:
                template['filename'] = 'changed.pptx'
                app.state.store.put('attachment', template)
            if variant == 'template_missing':
                mission['template_id'] = 'missing'
        if variant.startswith('image') or variant.startswith('template_image'):
            buf = io.BytesIO()
            Image.new('RGB', (100, 50), 'blue').save(buf, format='PNG')
            upload = client.post('/api/attachments?filename=synthetic.png', content=buf.getvalue())
            assert upload.status_code == 200
            image_id = upload.json()['id']
            attachment = app.state.store.get('attachment', image_id)
            mission.setdefault('attachments', []).extend([{'id': image_id, 'kind': 'image'}] if variant != 'image_missing' else [])
            mission.setdefault('source_revisions', {}).setdefault('attachment', {})[image_id] = revision_hash(attachment)
            if variant in {'image_changed', 'template_image_changed_picture'}:
                attachment['filename'] = 'changed.png'
                app.state.store.put('attachment', attachment)
        for i in range(2):
            outline = timed_outline(60, 0)
            outline['slides'][0].update(title=f'Section {i + 1}', speaker_notes=f'Notes {i + 1}')
            if i == 0:
                outline['slides'][0]['flow_steps'] = ['Consent', 'Issue']
            if i == 1 and image_id:
                outline['slides'][0].update(image_id=image_id, image_caption='Synthetic blue panel')
            if variant == 'overflow' and i == 1:
                outline['slides'][0]['body'] = 'Explicit consent ' + 'x' * 701
            output = json.dumps(outline)
            author = {'bulter_id': 'a', 'section_id': f'section-{i + 1}', 'draft_revision': 1,
                      'status': 'completed', 'output': output}
            reviewer = {'bulter_id': 'b', 'section_id': author['section_id'], 'status': 'completed',
                'output': json.dumps({'draft_hash': draft_hash(output), 'criteria': [
                    {'criterion_id': 'criterion-1', 'result': 'pass', 'reason': 'Synthetic', 'evidence_quotes': ['Explicit consent']}]})}
            mission['steps'].extend([author, reviewer])
        if variant == 'stale_review':
            mission['steps'][0]['output'] += ' '
        app.state.store.put('mission', mission)
        before = copy.deepcopy(mission)
        from unittest.mock import patch
        from src.presentation_builder import compose_presentation as real_compose

        def compose_with_source_change(*args, **kwargs) -> bytes:
            """Change persisted input while composition is running in its worker."""
            data = real_compose(*args, **kwargs)
            if variant == 'mission_during':
                changed = copy.deepcopy(mission)
                changed['prompt'] = 'Changed brief during composition'
                app.state.store.put('mission', changed)
            elif variant in {'image_during', 'template_during'}:
                asset_id = image_id if variant == 'image_during' else template_id
                changed = app.state.store.get('attachment', asset_id)
                changed['filename'] = 'changed-during-composition'
                app.state.store.put('attachment', changed)
            return data

        with patch('src.app.compose_presentation', side_effect=compose_with_source_change):
            response = client.get('/api/missions/sections/outline/pptx')
        if variant not in {'valid', 'image_valid', 'template_valid', 'template_image_valid'}:
            assert response.status_code == 409
            assert app.state.store.get('section_draft', 'sections') is None
        else:
            assert response.status_code == 200
            assert response.headers['x-artifact-sha256'] == hashlib.sha256(response.content).hexdigest()
            assert 'artifact-review-not-assessed' in response.headers['x-artifact-purpose']
            assert response.headers['cache-control'] == 'no-store'
            from unittest.mock import patch
            with patch('src.app.compose_presentation', side_effect=AssertionError('Do not rebuild retained bytes')):
                repeat = client.get('/api/missions/sections/outline/pptx')
            assert repeat.status_code == 200 and repeat.content == response.content
            retained = app.state.store.get('section_draft', 'sections')
            assert retained['artifact_review_status'] == retained['acceptance_status'] == 'not_assessed'
            deck = Presentation(io.BytesIO(response.content))
            assert len(deck.slides) == 2
            if variant in {'template_valid', 'template_image_valid'}:
                source = Presentation(io.BytesIO(office('pptx', 'Old sample')))
                assert deck.slide_width == source.slide_width and deck.slide_height == source.slide_height
            text = office_paragraphs(response.content, 'draft.pptx', include_notes=True)
            evidence_response = client.get('/api/missions/sections/outline/review-text')
            assert evidence_response.status_code == 200
            evidence = evidence_response.json()
            assert evidence['artifact_sha256'] == hashlib.sha256(response.content).hexdigest()
            assert json.loads(evidence['review_text']) == {'artifact_sha256': evidence['artifact_sha256'], 'paragraphs': text}
            assert evidence['review_text_sha256'] == draft_hash(evidence['review_text'])
            assert evidence_response.headers['x-review-text-sha256'] == evidence['review_text_sha256']
            assert evidence_response.headers['cache-control'] == 'no-store'
            assert evidence['artifact_review_status'] == evidence['acceptance_status'] == 'not_assessed'
            assert client.get('/api/missions/sections/outline/review-text').content == evidence_response.content
            assert 'Section 1' in text and 'Section 2' in text and 'Consent' in text and 'Issue' in text
            assert any('Notes 2' in part for part in text)
            assert 'Old sample' not in text
            for index, slide in enumerate(deck.slides):
                notes = slide.notes_slide.notes_text_frame.text
                provenance_text = notes.split('Section assembly provenance (application-generated):\n', 1)[1].split('\nSpeaking time:', 1)[0]
                provenance = json.loads(provenance_text)
                assert provenance == {'mission_id': 'sections', 'assembled_slide_id': f'section-{index + 1}-slide-1',
                    'section_id': f'section-{index + 1}', 'source_slide_id': 'slide-1',
                    'draft_sha256': draft_hash(before['steps'][index * 2]['output']), 'reviewer_id': 'b',
                    'artifact_review': 'not_assessed', 'user_acceptance': 'not_assessed'}
                assert notes.startswith(f'Notes {index + 1}\n')
                assert draft_hash(before['steps'][(1 - index) * 2]['output']) not in notes
            if image_id:
                assert any(shape.shape_type == 13 for shape in deck.slides[1].shapes)
        if variant != 'mission_during':
            assert app.state.store.get('mission', mission['id']) == before
        else:
            assert app.state.store.get('mission', mission['id'])['prompt'] == 'Changed brief during composition'
        assert app.state.store.all('artifact') == []
        assert client.get('/api/missions/sections/export/pptx').status_code == 400


@pytest.mark.parametrize('review_text', [False, True])
@pytest.mark.parametrize('change', ['none', 'bytes', 'hash', 'projection', 'owner', 'revision', 'mission'])
def test_retained_section_inspection_survives_restart_and_rejects_changes(tmp_path: Path, change: str, review_text: bool) -> None:
    """A restart keeps identical inspection bytes; changed evidence fails closed."""
    import copy
    from unittest.mock import patch
    from src.app import draft_hash
    from src.tests.test_mission_reliability import timed_outline
    database = tmp_path / 'retained-section.sqlite3'
    app = create_app(database)
    output = json.dumps(timed_outline(60, 0))
    mission = {'id': 'retained', 'status': 'completed', 'sections': ['Consent'],
        'team': [{'id': 'a'}, {'id': 'b'}], 'duration_budget_seconds': 60,
        'review_criteria': ['Consent'], 'acceptance_status': 'not_assessed', 'steps': [
            {'bulter_id': 'a', 'section_id': 'section-1', 'draft_revision': 1, 'status': 'completed', 'output': output},
            {'bulter_id': 'b', 'section_id': 'section-1', 'status': 'completed', 'output': json.dumps({
                'draft_hash': draft_hash(output), 'criteria': [{'criterion_id': 'criterion-1', 'result': 'pass',
                    'reason': 'Synthetic', 'evidence_quotes': ['Explicit consent']}]})}]}
    with TestClient(app) as client:
        client.headers['x-bulter-token'] = app.state.csrf
        app.state.store.put('mission', mission)
        response = client.get('/api/missions/retained/outline/pptx')
        assert response.status_code == 200
    record = app.state.store.get('section_draft', 'retained')
    if change == 'bytes':
        record['raw'] = base64.b64encode(b'Changed').decode()
    elif change == 'hash':
        record['sha256'] = '0' * 64
    elif change == 'projection':
        record['paragraphs'] = ['Changed text']
    elif change == 'owner':
        record['mission_id'] = 'other'
    elif change == 'revision':
        record['mission_revision'] = '0' * 64
    elif change == 'mission':
        mission['prompt'] = 'Changed mission brief'
        app.state.store.put('mission', mission)
    app.state.store.put('section_draft', record)
    before = copy.deepcopy(record)
    restarted = create_app(database)
    with TestClient(restarted) as client, patch('src.app.compose_presentation', side_effect=AssertionError('Do not regenerate')):
        client.headers['x-bulter-token'] = restarted.state.csrf
        result = client.get('/api/missions/retained/outline/' + ('review-text' if review_text else 'pptx'))
        assert result.status_code == (200 if change == 'none' else 409)
        if change == 'none':
            if review_text:
                assert result.json()['artifact_sha256'] == response.headers['x-artifact-sha256']
                assert result.json()['review_text_sha256'] == draft_hash(result.json()['review_text'])
                assert result.json()['artifact_review_status'] == 'not_assessed'
            else:
                assert result.content == response.content
            assert result.headers['x-artifact-sha256'] == response.headers['x-artifact-sha256']
        assert restarted.state.store.get('section_draft', 'retained') == before
        assert restarted.state.store.get('mission', 'retained')['acceptance_status'] == 'not_assessed'
        assert client.get('/api/missions/retained/export/pptx').status_code == 400


@pytest.mark.parametrize('problem', ['unpaired', 'missing_config', 'missing_fonts', 'config_directory', 'fonts_file'])
def test_render_font_inputs_reject_before_output(tmp_path: Path, monkeypatch, problem: str) -> None:
    """Explicit font lookup inputs cannot fall back silently or overwrite configuration."""
    import hashlib
    from scripts.render_presentation import render_presentation
    source = tmp_path / 'source.pptx'
    source.write_bytes(office('pptx', 'Synthetic slide'))
    config = tmp_path / 'font.conf'
    fonts = tmp_path / 'fonts'
    if problem == 'config_directory':
        config.mkdir()
    elif problem != 'missing_config':
        config.write_text('<fontconfig/>')
    if problem == 'fonts_file':
        fonts.write_text('not a directory')
    elif problem != 'missing_fonts':
        fonts.mkdir()
    monkeypatch.setattr('scripts.render_presentation.shutil.which', lambda name: name)
    with pytest.raises((ValueError, OSError)):
        render_presentation(source, hashlib.sha256(source.read_bytes()).hexdigest(), tmp_path / 'output',
                            config, None if problem == 'unpaired' else fonts)
    assert not (tmp_path / 'output').exists()


@pytest.mark.parametrize('panel', [False, True])
def test_body_typography_respects_reserved_citation_panel(panel: bool) -> None:
    """Avoid font-metric line inflation and shape growth into the citation panel."""
    from pptx.enum.text import MSO_AUTO_SIZE
    from src.presentation_builder import compose_presentation
    body = 'Synthetic credential issuance and verification. ' * 8
    slide = {'title': 'Wallet', 'body': body, 'speaker_notes': 'Test', 'duration_seconds': 60,
             'flow_steps': ['Consent', 'Issue'] if panel else [],
             'claims': [{'evidence': [{'source_id': 's', 'quote': 'Evidence'}]}]}
    deck = Presentation(io.BytesIO(compose_presentation({'slides': [slide], 'discussion_seconds': 0},
                        [{'source_id': 's', 'title': 'Reference'}])))
    shapes = [shape for shape in deck.slides[0].shapes if shape.has_text_frame]
    text = next(shape for shape in shapes if shape.text == body)
    source = next(shape for shape in shapes if shape.text == 'S1: Reference')
    assert text.text_frame.auto_size == MSO_AUTO_SIZE.NONE
    assert text.top + text.height < source.top
    paragraph = text.text_frame.paragraphs[0]
    assert paragraph.font.size.pt == (20 if panel else 22)
    assert paragraph.line_spacing.pt == pytest.approx((20 if panel else 22) * 1.2)
    assert text.text == body  # No hidden truncation or content rewrite.


def test_content_order_diagnostic_preserves_primary_interleaving_finding(tmp_path: Path, monkeypatch) -> None:
    """Adjacent diagram text can split body sentences without omitting their glyphs."""
    from types import SimpleNamespace
    from scripts.render_presentation import independent_text_check, text_presence
    expected = ['Holder stores credentials; verifier checks consent.']
    primary = text_presence(expected, 'Holder stores credentials; Issue credential\nverifier checks consent. Verify proof')
    monkeypatch.setattr('scripts.render_presentation.shutil.which', lambda _: 'pdftotext')

    def extract(command: list, **kwargs) -> SimpleNamespace:
        return SimpleNamespace(stdout=(b'Holder stores credentials;\nverifier checks consent.\nIssue credential\nVerify proof\f'
                                       if '-raw' in command else b'Holder stores credentials; Issue credential\nverifier checks consent.\f'))

    monkeypatch.setattr('scripts.render_presentation.subprocess.run', extract)
    secondary = independent_text_check(tmp_path / 'panels.pdf', [expected])
    assert secondary['ordering'] == 'content_stream'
    assert secondary['pages'][0]['state'] == 'present'
    assert primary['state'] == 'needs_review' and primary['missing_fragments'] == expected


@pytest.mark.parametrize('field', ['title', 'body', 'speaker_notes', 'flow_steps'])
@pytest.mark.parametrize('markup', [r'$\rightarrow$', r'\(x+1\)', r'\[x+1\]'])
def test_composer_rejects_unrendered_math(field: str, markup: str) -> None:
    """Unsupported math must not silently appear as raw markup in a delivered deck."""
    from src.presentation_builder import compose_presentation
    slide = {'slide_id': 'slide-1', 'title': 'Wallet', 'body': 'Consent',
             'speaker_notes': 'Explain', 'duration_seconds': 60, 'flow_steps': ['Consent', 'Issue']}
    slide[field] = [markup, 'Issue'] if field == 'flow_steps' else markup
    with pytest.raises(ValueError, match='LaTeX math is not rendered'):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [])


def test_composer_preserves_currency_and_unicode_arrows() -> None:
    """Ordinary currency and native symbols remain literal, without text rewriting."""
    from src.presentation_builder import compose_presentation
    slide = {'slide_id': 'slide-1', 'title': 'Wallet', 'body': 'Cost $5; consent → issue',
             'speaker_notes': 'Cost $5', 'duration_seconds': 60}
    data = compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [])
    deck = Presentation(io.BytesIO(data))
    assert slide['body'] in [shape.text for shape in deck.slides[0].shapes if shape.has_text_frame]


@pytest.mark.parametrize('field', ['title', 'body', 'flow_steps', 'image_caption'])
@pytest.mark.parametrize('uppercase', [False, True])
def test_composer_rejects_visible_registered_source_uuid(field: str, uppercase: bool) -> None:
    """Internal source references must not leak into audience-facing prose."""
    from src.presentation_builder import compose_presentation
    identifier = '12345678-abcd-1234-abcd-123456789012'
    source = {'source_id': identifier, 'title': 'Official source'}
    slide = {'slide_id': 'slide-1', 'title': 'Wallet', 'body': 'Consent',
             'speaker_notes': 'Notes', 'duration_seconds': 60}
    text = '(' + (identifier.upper() if uppercase else identifier) + ')'
    slide[field] = [text, 'Issue'] if field == 'flow_steps' else text
    with pytest.raises(ValueError, match='Keep internal source IDs'):
        compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [source])
    assert slide[field] == ([text, 'Issue'] if field == 'flow_steps' else text)


def test_composer_preserves_structured_source_uuid_and_unrelated_identifiers() -> None:
    """Evidence/provenance survive while unrelated technical UUIDs stay valid prose."""
    from src.presentation_builder import compose_presentation
    identifier = '12345678-abcd-1234-abcd-123456789012'
    unrelated = '87654321-abcd-1234-abcd-123456789012'
    source = {'source_id': identifier, 'title': 'Official source', 'source_url': 'https://example.com/wallet'}
    slide = {'slide_id': 'slide-1', 'title': 'Wallet', 'body': unrelated,
             'speaker_notes': identifier, 'duration_seconds': 60,
             'claims': [{'claim': 'Consent', 'evidence': [{'source_id': identifier, 'quote': 'Consent'}]}]}
    deck = Presentation(io.BytesIO(compose_presentation({'slides': [slide], 'discussion_seconds': 0}, [source])))
    visible = '\n'.join(shape.text for shape in deck.slides[0].shapes if shape.has_text_frame)
    assert identifier not in visible and unrelated in visible and 'S1: Official source' in visible
    assert identifier in deck.slides[0].notes_slide.notes_text_frame.text
    assert any(run.hyperlink.address == source['source_url'] for shape in deck.slides[0].shapes
               if shape.has_text_frame for paragraph in shape.text_frame.paragraphs for run in paragraph.runs)


def test_photo_resume_rechecks_only_pending_recipients(tmp_path: Path, monkeypatch) -> None:
    """A changed local model must not consume a recovery attempt or receive a photo."""
    from fastapi import HTTPException
    from src.providers import ProviderError
    from src.tests.test_app import add_bot, wait_mission

    app = create_app(tmp_path / "photo-resume.sqlite3")
    checks, calls = [], []

    async def vision(bots):
        checks.append([bot["id"] for bot in bots])
        if len(checks) == 2:
            raise HTTPException(400, "Reviewer no longer supports vision.")

    async def stream(provider, model, system, messages, **kwargs):
        calls.append(messages[0]["images"])
        if len(calls) == 2:
            raise ProviderError("Synthetic interruption")
        yield "Synthetic result"

    monkeypatch.setattr("src.app.require_vision", vision)
    monkeypatch.setattr("src.app.generate", stream)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        team = [add_bot(client, name)["id"] for name in ("Author", "Reviewer")]
        photo = io.BytesIO()
        Image.new("RGB", (64, 64), "blue").save(photo, format="PNG")
        key = client.post("/api/attachments?filename=sample.png", content=photo.getvalue()).json()["id"]
        result = client.post("/api/missions", json={"prompt": "Review image", "bulter_ids": team,
                                                    "attachment_ids": [key]})
        assert result.status_code == 200
        parent = wait_mission(client)
        assert parent["status"] == "failed"
        url = f"/api/missions/{parent['id']}/resume"
        assert client.post(url, json={}).status_code == 400
        assert len(calls) == 2 and app.state.store.count("mission") == 1
        assert client.post(url, json={}).status_code == 200
        child = wait_mission(client)
        assert child["status"] == "completed" and child["reused_step_count"] == 1
        assert checks == [team, team[1:], team[1:]]
        assert len(calls) == 3 and calls[2] == calls[0]


def test_composition_checks_only_displayed_citation_placeholders() -> None:
    """A template marker in a cited title would survive in the footer and notes."""
    from src.presentation_builder import compose_presentation

    slide = dict(title="Issuance", body="Consent", speaker_notes="Explain consent",
                 duration_seconds=60, claims=[{"evidence": [{"source_id": "s1", "quote": "Consent"}]}])
    manifest = {"slides": [slide], "discussion_seconds": 0}
    sources = [{"source_id": "s1", "title": "Guide {{year}}"}]
    with pytest.raises(ValueError, match="placeholder"):
        compose_presentation(manifest, sources)
    sources.append({"source_id": "unused", "title": "{{unused}}"})
    sources[0]["title"] = "Guide 2026"
    deck = Presentation(io.BytesIO(compose_presentation(manifest, sources)))
    assert any("Guide 2026" in shape.text for shape in deck.slides[0].shapes if shape.has_text_frame)


@pytest.mark.parametrize("rendered,missing", [
    ("Consent", ["Con sent", "Consent"]),
    ("Consent\nConsent", ["Consent"]),
    ("Consent Consent Consent", []),
])
def test_render_requires_each_repeated_fragment(rendered: str, missing: list[str]) -> None:
    """One extracted occurrence cannot satisfy multiple identical labels."""
    from scripts.render_presentation import text_presence

    result = text_presence(["Consent", "Con sent", "Consent"], rendered)
    assert result["missing_fragments"] == missing
    assert result["state"] == ("needs_review" if missing else "present")


def test_render_cross_check_recovers_only_one_missing_copy() -> None:
    """An extractor can recover one instance while another remains absent."""
    from scripts.render_presentation import compare_missing

    assert compare_missing(["Consent", "Consent"], ["Consent"]) == {
        "primary_missing_found_by_secondary": ["Consent"], "missing_in_both": ["Consent"]}


def test_panel_ink_keeps_legible_brand_color() -> None:
    """Preserve dark blue on white but replace it against a similarly dark fill."""
    from src.presentation_builder import panel_text_color

    assert panel_text_color("FFFFFF", "203647") == "203647"
    assert panel_text_color("101820", "203647") == "FFFFFF"
    assert panel_text_color("FFFFFF", "FFFFAA") == "000000"


@pytest.mark.parametrize("master,layout,expected", [
    ("101820", None, "FFFFFF"),
    ("FFFFFF", "101820", "FFFFFF"),
    ("101820", "FFFFFF", "000000"),
])
def test_composed_text_contrasts_with_inherited_solid_background(master, layout, expected) -> None:
    """Generated text follows the selected layout before the master without changing either."""
    from pptx.dml.color import RGBColor
    from src.presentation_builder import compose_presentation

    template = Presentation(io.BytesIO(office("pptx", "Sample")))
    blank = min(template.slide_layouts, key=lambda candidate: len(candidate.placeholders))
    for owner, color in ((template.slide_master, master), (blank, layout)):
        if color:
            fill = owner.background.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor.from_string(color)
    source = io.BytesIO()
    template.save(source)
    slide = dict(title="Schedule", body="Demo body", speaker_notes="Demo notes",
                 duration_seconds=60, claims=[{"evidence": [{"source_id": "s1", "quote": "Demo"}]}])
    data = compose_presentation({"slides": [slide], "discussion_seconds": 0},
                                [{"source_id": "s1", "title": "Guide"}], source.getvalue())
    deck = Presentation(io.BytesIO(data))
    texts = [shape for shape in deck.slides[0].shapes if shape.has_text_frame
             and (shape.text in ("Demo body", "S1: Guide") or "validation pending" in shape.text)]
    assert len(texts) == 3
    assert all(str(shape.text_frame.paragraphs[0].font.color.rgb) == expected for shape in texts)
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(io.BytesIO(data)) as output:
        for part in (template.slide_master.part, blank.part):
            name = str(part.partname).lstrip("/")
            assert output.read(name) == original.read(name)


@pytest.mark.parametrize("background,override,expected", [
    ("mapped", False, "FFFFFF"),
    ("mapped", True, "000000"),
    ("solid", False, "FFFFFF"),
    ("gradient", False, "000000"),
    ("transformed", False, "000000"),
])
def test_theme_background_text_color(background: str, override: bool, expected: str) -> None:
    """Follow theme mappings only when the background is an unmodified solid."""
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls
    from src.presentation_builder import compose_presentation

    template = Presentation(io.BytesIO(office("pptx", "Sample")))
    master = template.slide_master._element
    master.xpath("./p:clrMap")[0].set("bg1", "dk2")
    layout = min(template.slide_layouts, key=lambda item: len(item.placeholders))._element
    if override:
        mapping = layout.xpath("./p:clrMapOvr")[0]
        mapping.clear()
        colors = dict(master.xpath("./p:clrMap")[0].attrib, bg1="lt1")
        mapping.append(parse_xml(f'<a:overrideClrMapping {nsdecls("a")}/>'))
        mapping[0].attrib.update(colors)
    if background == "gradient":
        master.xpath("./p:cSld/p:bg/p:bgRef")[0].set("idx", "1002")
    if background in {"solid", "transformed"}:
        transform = '<a:tint val="10000"/>' if background == "transformed" else ""
        layout.xpath("./p:cSld")[0].insert(0, parse_xml(
            f'<p:bg {nsdecls("p", "a")}><p:bgPr><a:solidFill><a:schemeClr val="dk2">'
            f'{transform}</a:schemeClr></a:solidFill></p:bgPr></p:bg>'))
    source = io.BytesIO()
    template.save(source)
    slide = dict(title="Demo", body="Body", speaker_notes="Explain", duration_seconds=60)
    data = compose_presentation({"slides": [slide], "discussion_seconds": 0}, [], source.getvalue())
    deck = Presentation(io.BytesIO(data))
    body = next(s for s in deck.slides[0].shapes if s.has_text_frame and s.text == "Body")
    assert str(body.text_frame.paragraphs[0].font.color.rgb) == expected
