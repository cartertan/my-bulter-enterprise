## Mission files and photos

Each new mission accepts up to five attachments. Open **Missions**, choose files, review the extracted text or photo preview, choose Bulters and start the mission. Completed and failed missions retain their selected references for review. Detach removes a file from the current selection; it does not delete its locally retained source.

| Input | Analysis | Limits |
| --- | --- | --- |
| TXT, Markdown, text PDF | Extracted text | 10 MB/file; 12,000 extracted characters combined |
| DOCX, PPTX | Text and tables | Embedded pictures, charts, notes and scanned content are not visually analyzed |
| PNG, JPEG, WebP | Ollama vision | Still photos, at most 20 megapixels; normalized JPEG at up to 1600 pixels |

Files are stored in the instance's private runtime database, excluded from source releases. They are not imported into Obsidian or shared memory. At most 200 attachments can be retained in this initial implementation. There is no automatic cleanup or deletion. Upload only files you intend to retain locally.

## Choose the output behaviour

| Mode | Result |
| --- | --- |
| Analyze / use as reference | A normal analysis with standard Word and PowerPoint downloads |
| Create new content using its design | A new copy with proposed text substitutions in the selected Office sample |
| Edit existing document or slides | A new copy with only requested text substitutions |
| Fill explicit template placeholders | Replace `{{RESPONSE}}` and optional `{{REQUEST}}` in an Office template |

### Edit or reuse a Word document or PowerPoint file

1. In **Files & photos**, choose **Edit existing document or slides** or **Create new content using its design**. Select the DOCX or PPTX under **Office source / template**.
2. Choose one Bulter for a direct edit. For a reviewed edit, choose two Bulters in author and reviewer order and enter one to eight **structured review criteria**, one per line. The criteria are required for two-agent editing.
3. Specify the full original paragraph and replacement. Keep line breaks, tabs and citation labels where needed. For example, ask to change “Draft schedule” to “Revised schedule” while keeping the linked source label on the preceding line.
4. Start the mission. After successful completion, choose **Download using [filename]** for the edited copy. Inspect the result in Word or PowerPoint before sharing. The original upload stays unchanged.

The author returns a JSON object containing up to 100 replacements with `old` and `new` text. Each original paragraph must match exactly once. Identical repeated paragraphs cannot be targeted individually. The app rejects ambiguous or malformed proposals and changes that would discard Word page or column breaks.

Edit and design-reuse modes change text within the existing layout. Unselected sample wording remains. These modes cannot move objects, replace pictures, add slides or redraw charts. Longer text may overflow its original space.

### Fill placeholders

Place `{{RESPONSE}}` in a paragraph or slide text box and optionally include `{{REQUEST}}`. A marker can span formatted runs within a line. A break or tab inside a marker prevents matching. Replacement text starts with the first run’s formatting. Use **Download using [filename]** after completion. Structured review is unavailable in placeholder mode.

## Privacy and security

- All API uploads and previews require the instance session token and existing same-origin checks.
- Document extraction runs in a subprocess with a 30-second wall limit and CPU limit. Office ZIP and macro checks apply.
- Photos are decoded and re-encoded without original EXIF metadata before inference. The original upload remains in private storage.
- Every photo recipient must advertise Ollama `vision` capability. Photos currently cannot be sent to cloud providers or LM Studio. See [Ollama vision API](https://github.com/ollama/ollama/blob/main/docs/capabilities/vision.mdx).
- Documents require both mission cloud consent and separate attachment consent before any cloud team receives them. Filename, extracted content and derived handoffs can leave the Mac only with those approvals.
- Uploaded content is untrusted reference material, not authority to perform actions. Prompt boundaries reduce but cannot eliminate prompt-injection risk.
- Office exports reject embedded objects and external relationships except validated HTTPS citation links. The app does not open these links or run uploaded macros.

## Warnings

- Extraction covers supported text, not every visual element. Upload a separate photo/screenshot to analyze a visual with a local vision model.
- Large references are rejected without silent truncation. Split them into smaller missions.
- Model changes require human review for factual accuracy, missing edits, formatting and overflow before distribution. Source-preserving exports may retain original metadata and unedited content; inspect before sharing.

## Verification — 28 October 2026

- 104 automated tests passed, including authenticated upload, mission isolation, cloud-consent rejection, vision capability checks, image delivery and Word/PowerPoint source-preserving exports.
- Chrome uploaded and previewed a synthetic photo and Word sample; edit-mode and source selection were checked.
- Live local `gemma4:e4b` correctly read “SYNTHETIC UPLOAD TEST” from the test photo. Both installed `gemma4:e4b` and `qwen3.8:27b` reported vision capability.
- Cloud document inference was not exercised against a paid account. Exact edit generation remains dependent on the selected model returning valid replacements; ambiguous results are rejected.
- Existing test dependency warning: Starlette warns that its httpx-backed TestClient is deprecated. Tests passed; no dependency migration was made.

![Mission file and photo previews](screenshots/mission-attachments.jpg)

## Office citation links

- Template preflight and exports preserve structurally validated HTTPS hyperlinks without opening their targets. Links must use DNS-style hosts and the default HTTPS port; credentials, local/IP targets and malformed URLs are rejected.
- Other external relationships, embedded objects and active content remain unsupported. Unsafe Office edit sources fail before model generation.
- Citation preservation does not verify a publisher, claim or URL destination. Review citations and rendered output before sharing a deliverable. HTTP and non-HTTPS link schemes are not supported by this exception.

## Two-agent Office text review

- The reviewer receives the resulting file’s text, including PowerPoint speaker notes. The complete text must fit the review budget. The reviewer does not inspect rendered pages or slides.
- The app saves the edited file and binds its structured review to the file’s SHA-256 hash. Download requires a passing assessment for those exact bytes. A passing assessment still requires human review.
- After an interruption, use **Resume unfinished steps** when offered. If a completed review identifies issues, up to two revision rounds are supported. The app rechecks the retained file and text before reuse.
