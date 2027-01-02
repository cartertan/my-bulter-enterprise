## Mission reliability and artifact delivery remediation

### Unchanged failed outlines — 2 January 2027

- For #4, an explicit failed criterion previously cleared when a reviewer switched to PASS after the author only reformatted the same timed outline. Two regressions reproduced this for single and section drafts. The app retains the model verdict and keeps the failure unresolved across both revision rounds. Section assembly independently compares the retained outlines.
- An isolated simulated mission blocked PowerPoint export after the initial failure and again after a key-order change. A revised body and fresh passing review allowed draft export. Reopening the file confirmed the new wording. Acceptance remained unassessed.
- All 1,130 tests, three JavaScript checks and the 80-file preflight passed. A change to a parsed field alone does not establish that the author addressed the finding. Invalid reviewer responses and unrelated sections can still be retried without forcing a rewrite.

### Theme background contrast — 2 January 2027

- For #8, two regressions reproduced dark text on dark theme backgrounds. The compositor now resolves plain solid theme fills, including indexed background styles and layout color overrides. Unsupported fills retain the existing text color.
- Two isolated app missions used simulated author and reviewer responses. The hash-verified renders showed readable white body and footer text on dark blue backgrounds inherited through a master color mapping or selected directly on a layout. Both renders retained all expected text.
- All 1,128 tests, three JavaScript checks and the 80-file preflight passed. Gradients, images and transformed colors still require visual inspection. Acceptance remains unassessed.

### Text on dark template backgrounds — 2 January 2027

- For #8, a slide passed text extraction while its body and footer were almost invisible. The compositor now checks explicit solid sRGB backgrounds on the selected layout, falling back to the master only when the layout inherits its background. It preserves the preferred text color at 4.5:1 contrast or higher.
- Two cases failed before the fix. Isolated app runs with simulated responses produced hash-verified slides with readable text on both dark master and dark layout backgrounds. At the same scale, the body and footer regions went from zero light pixels to 1,192 and 296 respectively. Tests verified unchanged master and layout XML.
- All 1,123 tests, three JavaScript checks and the 80-file preflight passed. Theme references, gradients, images and transformed background colors still require visual inspection. User acceptance remains unassessed.

### Flow findings after invalid reviews — 2 January 2027

- For #4, the app now records every requested forbidden flow label check before processing reviewer output. Three regression cases reproduced missing findings after malformed JSON, a stale draft hash or an early false pass.
- In an isolated two-slide mission with simulated responses, the invalid review blocked outline export with HTTP 409. After restart, Chrome showed one match on slide 2, another on slides 1 and 2, and an absent label. Acceptance remained unassessed.
- All 1,119 tests, three JavaScript checks and the 80-file preflight passed. The checks cover exact labels within each retained outline. They cannot determine whether the workflow is correct.

### Flow diagram boundaries — 2 January 2027

- For #8, generated flow nodes and arrows now retain the template accent and use contrasting outlines scaled to the slide. Five theme cases verify editable shapes, fills, outlines and unchanged theme and master XML.
- Three isolated app missions used simulated responses and white, yellow or navy accents. All three hash-verified renders showed three distinct nodes and two arrows. Each yellow arrow region went from zero to 100 dark pixels at the same rendering scale.
- All 1,116 tests, three JavaScript checks and the 80-file preflight passed. These examples cover simple solid fills. Other backgrounds and final visual acceptance remain unverified.

### Slide title and flow label contrast — 1 January 2027

- For #8, white text could disappear against light template colors. The app now selects black when white falls below 4.5:1 contrast on the generated title or flow panel. Tests confirm that the original theme, master and fill colors remain intact.
- Three new theme cases failed before the change. All 1,115 tests, three JavaScript checks and the 80-file preflight passed afterward.
- An isolated app mission with simulated author and reviewer responses used a white header and yellow flow nodes. The hash-verified render showed the title and all three labels clearly. Pixel checks confirmed dark lettering in each region. The pale connector arrows remain unchanged. This does not assess arbitrary slide backgrounds or establish user acceptance.

### Recovery from deeply nested model output — 1 January 2027

- For #4, excessive JSON nesting previously caused an internal mission failure. Outline, review and revision parsing now report invalid output through their existing validation paths. Two regression cases reproduced the failure. A corrected revision completed after restart without replaying calls or modifying the parent.
- A separate isolated section mission used simulated responses. The invalid review retained the 1,920-second total and 120-second overrun against a 30-minute budget. The mission completed with issues, PowerPoint export returned HTTP 400 and acceptance remained unassessed.
- All 1,112 tests, three JavaScript checks and the 80-file preflight passed. Recovery from malformed output does not establish reviewer accuracy.

### Repeated slide labels — 1 January 2027

- For #8, both PDF text checks now count repeated normalized fragments per page. The comparison reports how many missing copies the second extractor recovered. Two regression cases reproduced the previous false pass.
- An isolated two-agent mission with simulated responses exported a hash-verified slide. Visual inspection and independent extraction confirmed all three copies of Consent in the title, body and diagram. Removing one copy from the extracted text flagged one missing occurrence.
- All 1,110 tests, three JavaScript checks and the 80-file preflight passed. Counts cannot verify placement or clipping. Visual fidelity across templates and user acceptance remain open.

### Reviewer evidence and slide citations — resumed #4 and #8

- A valid timed outline previously allowed a passing review based on a JSON key, a slide ID or punctuation spanning separate fields. The validator now matches individual decoded content fields and complete ordered flow arrays. Ordinary prose still supports literal quotations. This checks evidence presence only. A reviewer can still misinterpret a real passage.
- An isolated app check with simulated responses returned completed_with_issues for a field-name quotation and completed for the body quotation. Both left acceptance unassessed.
- The compositor now rejects unresolved double-brace markers in cited source titles. Unused titles do not block composition. A synthetic slide rendered with the corrected citation, three flow labels and a visible title. The primary PDF extractor flagged an unmapped glyph in the title. Independent extraction found all seven text fragments. The render warning remains visible.
- Both issues remain open for broader model accuracy and template fidelity checks. The earlier daily-use review covers the other five issues.

### Daily-use review — 24 December 2026

The five active issues are ready for one acceptance review on draft PR #10. The checks below used synthetic data. Issues #4 and #8 remain deferred. Issue #9 tracks progress.

| Issue | Verified behavior | What to check during acceptance |
| --- | --- | --- |
| #2 Output recovery | Local output exhaustion retained the partial draft. Only explicit opt-in allowed handoff. Completed Office export stayed blocked. | Confirm the incomplete status is clear before continuing. |
| #3 Large inputs | A two-section local run resumed only the unfinished review after restart. Duplicate resume was rejected. | Check section coverage and exact quotations against a representative source. |
| #5 Preferences | Oversized selections stopped before inference. A smaller selection retained its revision and excluded demo material. Revocation blocked affected handoffs. | Check the selected notes and how the result applies them. |
| #6 Office edits | Local author and reviewer runs produced downloadable Word and PowerPoint edits. | Open a typical edited file in Office and inspect the changes and layout. |
| #7 Citations | Both formats retained the original clickable label and HTTPS destination. | Check citation placement and destination in the same edited file. |

On revision f3487a0, a separate headless Chrome check used deterministic author and reviewer responses. After restarting the isolated app, the browser opened each mission from history and downloaded its reviewed template. Both saved files matched the recorded SHA-256 values. Reopening each file verified the revised text, line break, citation label and destination. This covered ordinary two-line edits. Complex layouts and factual accuracy still require inspection.

The release check passed 1,100 tests, three JavaScript syntax checks and the 80-file source preflight. One Starlette test-client deprecation warning remains. No user acceptance, merge or release is recorded by these checks.

### Oversized required notes — 23 December 2026

- For #3 and #5, the previous error advised deactivating notes, which can revoke access across missions. The updated guidance explains how to reduce the current selection without changing saved permissions.
- A new two-agent regression failed on the previous message. It verifies that an oversized selection starts no calls and creates no mission. Retrying with two notes preserves their order and revisions for both agents. All 1,100 tests, three JavaScript checks and the 80-file preflight passed.
- A separate isolated app check rejected nine synthetic selections before inference. A retry with one preference completed using local Ollama. The output followed the selected instruction and excluded the demo marker. All ten notes stayed active and the recorded revision matched. Acceptance remained unassessed.
- Remaining validation for the active scope is a final browser check of the reviewed Office download path and consolidated evidence review. Issues #4 and #8 remain deferred.

### Local two-agent Office validation — 23 December 2026

- For #6 and #7, corrected contradictory instructions in the [attachment guide](MISSION_ATTACHMENTS.md) for team size, review, placeholders and HTTPS citations. Existing two-agent regression cases now reopen the reviewed downloads, inspect the clickable label and destination, and compare every unrelated package part.
- Two isolated app missions used local Ollama inference for both author and reviewer. Each edited a synthetic schedule below a citation. Both steps used the pinned preference and excluded a misleadingly titled demo. Word and PowerPoint downloads returned HTTP 200 and matched the reviewed hashes. Only the expected document or slide XML changed. The original citation and line break survived.
- All 12 focused cases and all 1,099 release tests passed, along with three JavaScript checks and the 80-file preflight. This check covered ordinary two-line templates. It did not assess complex layouts or establish user acceptance.

### Changes to existing Office line counts — 23 December 2026

- Exact replacements in new Word and PowerPoint missions now rebuild ordinary separators when the requested sequence changes. This prevents duplicate blank lines. Edits that would discard Word page or column breaks are rejected. Older missions retain their original matching rules.
- Ten new tests failed before the fix and passed afterward. Release checks passed with 1,099 tests, three JavaScript checks and the 80-file preflight.
- Two isolated missions with simulated authors and reviewers inserted a line after a citation. Both HTTP 200 downloads matched the reviewed hashes. Reopening verified the intended three lines, linked label and original HTTPS destination. Desktop layout and live model behavior remain unverified. Acceptance remained unassessed.

### Large-input recovery validation — 22 December 2026

- For #3, a new regression fills the entire JSON-escaped author allowance. After a simulated review failure and app restart, the reviewer receives the identical draft, full synthetic reference and pinned preference.
- A separate isolated two-section run used local Ollama inference, a 15,792-character synthetic source and a required preference. The harness interrupted the fourth step before dispatch. After restarting the app against the same database, only the final review ran. The first three steps and parent history were unchanged. Duplicate resume returned HTTP 409.
- All 1,089 tests, three JavaScript checks and the 80-file preflight passed. No production change was needed. Character limits do not guarantee model token capacity. Acceptance stayed unassessed.

### Author preferences during handoff — 22 December 2026

- For #5 and #3, each handoff checks the notes used by earlier agents in the same section, even when the receiving agent selects no notes. Editing or disabling an author-only preference stops the next call and preserves completed steps.
- Two regressions failed before the fix. Both passed afterward alongside an unchanged-note control. All 1,088 tests, three JavaScript checks and the 80-file preflight passed.
- A separate isolated three-agent API check disabled the author’s note during the second simulated call. The third call was blocked, the first two steps remained complete and resume returned HTTP 409. Previously sent text cannot be recalled. Acceptance remains unassessed.

### Shared memory changes during a mission — 21 December 2026

- For #5, the app now checks the receiving Bulter’s current permissions before sending selected notes. Revoking shared access stops the next affected call and preserves the completed draft. Granting access does not add notes to an active mission.
- Both automatic and required-note tests reproduced the unwanted second call before the fix. All 1,085 tests, three JavaScript checks and the 80-file preflight passed afterward.
- Separate isolated API checks with simulated models confirmed that a new grant left only the originally eligible private preference available and revocation stopped the second call. Previously transmitted text cannot be recalled. User acceptance remains open.

### Retaining the last partial response — 21 December 2026

- For #2, the Ollama, LM Studio and OpenRouter adapters now keep visible text when the final event also reports a length limit. The mission still records partial output and requires explicit consent for handoff.
- Five synthetic regressions failed before the fix and passed afterward. Release checks passed with 1,083 tests, three JavaScript checks and the 80-file preflight.
- An isolated app restart test with simulated provider responses verified both chunks survived, hidden reasoning stayed out of the handoff, and both Office exports remained blocked. Acceptance stayed unassessed. Live provider emission of this particular event shape remains unverified.

### Office edit targets — 20 December 2026

- Authors now receive native line breaks and tabs in editable text. New missions distinguish paragraphs that previously looked identical after separators were removed. Older missions keep their original matching rules.
- Three focused cases failed before the fix. Shortening the author instructions restored the existing context boundary test. All 1,078 tests, three JavaScript checks and the 80-file preflight passed.
- Four isolated Word and PowerPoint missions with simulated responses returned HTTP 200 downloads. Both solo and two-agent edits preserved the intended three lines. Reviewer inputs matched the reopened outputs. Acceptance remained `not_assessed`. Live model behavior and desktop layout remain unverified.

### Reusing existing line breaks — 20 December 2026

- Word and PowerPoint edits now reuse matching native separators so replacing multiple lines preserves their separate styling without duplicating breaks. A blank line can stay blank or receive text.
- Four cases reproduced the failure. All six new cases passed, along with the full 1,076-test suite, three JavaScript checks and the 80-file preflight.
- Isolated two-agent missions with simulated responses returned both downloads over HTTP 200. Reviewer text and reopened files matched the intended three lines. Acceptance remained `not_assessed`. Different separator sequences retain the previous behavior. Desktop layout remains unverified.

### Multiline exact edits — 20 December 2026

- New line breaks in exact replacements use native Word and PowerPoint elements in ordinary runs. Word tabs use native tab elements. Added lines around an unambiguous unchanged citation stay outside the link.
- Four new regressions failed before the fix and passed afterward. All 1,070 tests, three JavaScript checks and the 80-file preflight passed.
- Two isolated edit missions with simulated authors and reviewers returned HTTP 200 downloads. Reopened text matched reviewer input after normalizing PowerPoint soft breaks. Both original citation targets and labels remained intact. Acceptance stayed `not_assessed`. Desktop rendering and changes to existing break positions remain unverified.

### Office reviewer text — 20 December 2026

- New Office edit reviews retain Word tabs and line breaks and PowerPoint soft breaks in slides and speaker notes. Version 4 preserves these separators when validating downloads. Earlier reviews still verify against their original text. Author edit targets remain unchanged.
- Word and PowerPoint regressions failed before the fix. Release checks passed with 1,066 tests, three JavaScript checks and the 80-file preflight.
- In an isolated two-agent Word mission with simulated responses, the reviewer received the exact paragraphs reopened from the HTTP 200 download, including tab-separated amounts. Acceptance remained `not_assessed`. Live review quality and desktop rendering remain unverified.

### PowerPoint placeholder line breaks — 20 December 2026

- Multiline requests and responses in ordinary PowerPoint template runs now use native soft breaks. Blank lines and run styling survive export. A shared limit bounds the extra formatting copied across slides.
- The styled split-marker regression failed before the change. Both new tests and all 1,065 tests passed, along with three JavaScript checks and the 80-file preflight.
- An isolated app mission with a simulated author returned a completed PPTX download (HTTP 200). Reopening confirmed the line breaks and only the first slide XML changed. Acceptance remained `not_assessed`. Desktop rendering and text fit remain unverified.

### Adjacent citations — 20 December 2026

- Exact Word and PowerPoint edits keep distinct destinations when inserting plain prose between touching citation labels with a unique ordered match. Adjacent PowerPoint runs sharing a relationship remain grouped.
- All 16 new cases failed before the fix and passed afterward. Release checks passed with 1,063 tests, three JavaScript syntax checks and the source preflight.
- Two isolated app missions with simulated author responses returned HTTP 200 downloads. Reopening both files confirmed the exact wording and both original URLs. Acceptance remained `not_assessed`. Desktop Office interaction and user acceptance remain unverified.

### Citations at paragraph boundaries — 20 December 2026

- Word and PowerPoint exact edits now keep added prose outside unchanged links at either end of a paragraph, including repeated labels with distinct destinations when their order is unambiguous.
- Twelve new cases failed before the change. Two isolated app missions with simulated authors and reviewers produced downloads matching their reviewed hashes. Both reopened with the intended wording, clickable label and original HTTPS destination.
- All 1,047 tests, three JavaScript checks and the 80-file preflight passed. Ambiguous matches and multiline additions at paragraph boundaries retain the previous behavior. User acceptance remains unassessed.

### Standalone Office citations — 20 December 2026

- When an exact edit adds prose around a standalone citation, the original label stays clickable and the added text remains plain. This covers unambiguous single-line additions in Word and PowerPoint. Renamed labels, ambiguous matches and multiline changes retain the previous edit behavior.
- Six cases failed before the fix. Two isolated app missions with simulated authors exported successfully. Both reopened files preserved the original HTTPS target and clickable label. Only the Word body or first slide XML changed.
- All 1,035 tests, three JavaScript checks and the 80-file preflight passed. The checks did not assess source accuracy or rendered layout.

### Interrupted Office placeholders — 20 December 2026

- Word and PowerPoint template exports now leave marker fragments separated by a line break or tab untouched. A formatting change alone can still split a valid marker across runs.
- Three regression cases failed before the fix. Isolated app checks rejected three templates without an intact response marker before generation. Three templates containing both broken and intact markers exported successfully with simulated generation. Reopening each file confirmed only the intact marker changed.
- All 1,027 tests, three JavaScript checks and the 80-file preflight passed. These checks cover placeholder replacement, leaving exact paragraph edits and review evidence unchanged.

### Word template line breaks and tabs — 20 December 2026

- Word placeholder exports now use native line breaks and tabs for inserted requests and responses. The regression covers mixed newline conventions, blank lines, split placeholders and adjacent bold and italic text.
- LibreOffice previously rendered a synthetic multiline response from the app on one line. After the fix, the three text lines appeared at 74, 89 and 118 points, preserving the blank line. A separate tab check placed the next value 36 points from the line start.
- All 1,024 tests, three JavaScript checks and the 80-file preflight passed. This covers Word placeholder exports. Tab positions depend on the template and native Microsoft Word rendering remains unverified.

### Code comments in standard Word downloads — 20 December 2026

- The Word exporter previously stripped leading hash marks from comments in fenced code samples. It now preserves those lines and resumes heading formatting after the matching closing fence.
- Three regression cases failed before the fix. In isolated Chrome, a simulated mission produced a Word download containing the original comment, indentation and subsequent heading style. LibreOffice also rendered the comment with its hash mark.
- All 1,023 tests, three JavaScript checks and the 80-file preflight passed. The change covers standard Word exports with backtick or tilde fences. Unfenced Markdown headings retain their existing behavior.

### PowerPoint footer attribution — 20 December 2026

- Standard PowerPoint exports keep the timestamp visible on every slide. Long or multiline footers now direct readers to speaker notes for the complete Bulter and model names. Short labels retain their original layout.
- Before the fix, a synthetic 60-character name and 180-character model ID produced a two-line footer that lost the timestamp and part of the ID. Afterward, LibreOffice rendered all three app export samples on one footer line. Reopening the files confirmed the full model ID and timestamp were retained.
- All 1,020 tests, three JavaScript checks and the 80-file preflight passed. Native PowerPoint rendering and template-specific layouts remain unverified by this check.

### Wide text in standard PowerPoint exports — 19 December 2026

- Standard response exports now estimate character widths before counting lines per slide. Previously, fourteen lines of 72 wide Latin letters could wrap past the slide edge.
- LibreOffice rendered the app's synthetic W sample with body text extending to 767 points on a 540-point slide before the fix. Afterward, all 1,008 characters fit across two slides, ending at 431 points on each. M and CJK samples also fit across two slides. Ordinary prose stayed on one slide.
- All 1,017 tests, three JavaScript checks and the 80-file preflight passed. Widths remain estimates. These measurements cover the tested renderer and standard exports only. Native PowerPoint and template-specific layouts remain separate checks.

### Interrupted history lookup — 19 December 2026

- After a lost response, the workspace now checks history up to three times for the submission ID. A second click on the same page cannot submit more work while confirmation is pending.
- In isolated Chrome, the Resume response was dropped, the first history read failed and the second returned stale data. A second Resume click was blocked. The third read recovered the simulated review with one submission and one new generation call.
- All 1,013 tests, three JavaScript checks and the 80-file source preflight passed. If all three reads miss the attempt, check history before retrying. The click guard is local to one page.

### Lost responses during recovery and review — 19 December 2026

- Resume, revision, section review and section revision now check history by submission ID if their response is lost. The app never repeats a provider request automatically. If the single lookup cannot confirm the attempt, check history before retrying.
- In isolated Chrome, dropping a successful Resume response still displayed the simulated reviewer result with one submission, one reused author step and one new reviewer call. Nine extended cases failed before the fix. All 1,013 tests, three JavaScript checks and the 80-file preflight passed afterward. Model quality and acceptance remain separate.

### Lost submission responses — 19 December 2026

- The composer gives each new mission a unique ID. If the submission response is lost, it checks history once for that exact ID without repeating the request. Reusing an existing ID is rejected even after restart.
- Headless Chrome discarded a successful submission response. The workspace recovered the result with one submission, one stored mission and one simulated generation call. All 1,013 tests, three JavaScript checks and the 80-file source preflight passed.
- If the history check fails or the mission is still being prepared, the outcome remains unknown. Check history before retrying. This recovery covers new missions only.

### Delayed progress responses — 19 December 2026

- Older state responses can no longer overwrite a confirmed mission or a newer progress update in the same browser page.
- In headless Chrome, delaying an empty history response until after submission previously hid the new mission. The same test now kept the mission visible, disabled Start while it ran and displayed the result automatically with one submission and one simulated generation call.
- All 1,011 tests, three JavaScript checks and the 80-file source preflight passed. This fix does not resolve uncertainty when the submission acknowledgement itself is lost.

### Recovering progress after submission — 19 December 2026

- The workspace now tracks a confirmed mission immediately, including recovery, revision and section review attempts. If the first progress request fails, the workspace retries reading progress without submitting the task again.
- Headless Chrome previously re-enabled Start after an interrupted first refresh. With the fix, Start stayed disabled until completion and the synthetic result appeared automatically. The app received one submission and made one simulated generation call.
- All 1,010 tests, three JavaScript checks and the 80-file source preflight passed. This covers a lost progress response after confirmed submission. An interrupted submission itself can still have an unknown outcome.

### Selecting draft text during generation — 19 December 2026

- Progress updates now preserve a text selection within one step while output grows. The selection clears when switching missions or when the text through the selection changes. Selections across steps are outside this fix.
- In headless Chrome with simulated generation, two progress updates previously cleared the selection. Repeating the same check kept “Synthetic draft” selected as the output grew. All 1,009 tests, three JavaScript checks and the 80-file source preflight passed.

### Inspecting attachments during generation — 19 December 2026

- Automatic updates previously closed the attachment a reader was inspecting every 1.2 seconds. The workspace now keeps expanded cards open for the same mission and attachment. Switching missions creates a separate preview.
- Headless Chrome displayed a synthetic photo across two automatic updates with one preview request while a simulated agent generated text. The extended regression failed before the change and passed afterward. All 1,008 tests, three JavaScript checks and the 80-file preflight passed. This checks display behavior only.

### Photo mission recovery — 19 December 2026

- Resume and revision now recheck vision support for models with remaining work before saving a new attempt. A failed check leaves the checkpoint available for retry.
- The reviewer-only regression reproduced an incorrect HTTP 200 before the fix. A separate two-section API check restarted the app with a simulated text-only reviewer. Recovery returned HTTP 400 without generating or saving an attempt. Restoring simulated vision support reused one step and completed the remaining three.
- All 1,008 tests, three JavaScript checks and the 80-file preflight passed. These checks cover recovery behavior with synthetic inputs. Live model quality and user acceptance remain separate.

### Photo mission capability checks — 19 December 2026

- A malformed Ollama response could trigger a server error or incorrectly indicate image support. Each selected model must now report a list of strings containing the exact entry `vision`.
- Five regression cases failed before the fix and passed afterward. In an isolated app API check with simulated Ollama responses, two malformed submissions returned HTTP 400 without creating a mission or starting generation. Retrying with valid metadata completed once with the synthetic photo.
- All 1,007 tests, three JavaScript checks and the 80-file preflight passed. Live model interpretation and final presentation quality remain unassessed by this check.

### Mission history photo previews — 19 December 2026

- Opening a photo in history now verifies the submitted revision before showing it. Changed or missing photos and legacy missions without a revision show a warning. New uploads retain their existing preview.
- Headless Chrome against the local app displayed the original synthetic image and blocked a substituted image in a second mission with simulated agents. The release check passed 1,002 tests, JavaScript syntax checks and the 80-file source preflight. Model quality and user acceptance remain separate.

### Attachment quota checks — 19 December 2026

- Uploads now count stored attachments using the SQLite index. Previously, each upload loaded and decoded every saved attachment just to check the 200-file limit.
- With 199 synthetic records containing 256 KiB each, peak Python allocations for the count fell from 104,416,069 to 1,823 bytes in one local comparison. This measures the quota check alone.
- Two simultaneous app API uploads competed for the last slot. One succeeded and one received HTTP 400, leaving exactly 200 records. The regression failed before the fix. All 1,001 tests, three JavaScript checks and the 80-file preflight passed afterward.

### Image integrity during generation — 18 December 2026

- The app checks selected images against their submission fingerprints before each model call and again before embedding them in a presentation. A changed or missing image stops the mission.
- Both regression cases reproduced an image substitution reaching the reviewer before the fix. All 1,000 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- A separate isolated API mission used simulated agents to produce a two-slide presentation. Both agents received the same normalized image. The downloaded file matched the reviewed hash and reopened with the expected body, notes and exact image bytes. Visual layout, live model quality and user acceptance remain unverified.

### Verify Office sources before regeneration — 18 December 2026

- A replacement file could keep the same visible wording but change a citation destination. Edits, presentation design reuse and regenerated template downloads now check the stored source against its submission fingerprint. Older missions without that fingerprint require a new mission for regeneration. Saved reviewed files retain their separate verification path.
- Six regression cases reproduced the defect across Word and PowerPoint. All 998 tests, three JavaScript checks and the 80-file preflight passed afterward.
- In an isolated app with simulated authors, Chrome showed the source warning for a substituted document. A valid download reopened with the updated wording and original HTTPS destination. This check did not assess citation accuracy or user acceptance.

### Section consistency rechecks — 18 December 2026

- A completed presentation recheck now distinguishes no detected conflict from an unreadable outline. Neither result starts a revision. The form no longer offers this slide check for completed untimed prose.
- Five regression cases failed before the change. All 992 tests, three JavaScript checks and the 80-file preflight passed afterward.
- Headless Chrome rechecked a completed two-section mission in the isolated app. The form reported no supported conflict, kept the original history and made no additional model calls. The agents were simulated. The check does not establish factual accuracy or user acceptance.

### Accurate recovery history — 18 December 2026

- Mission history now shows how many steps recovery actually reused and labels those steps. Older recoveries without a count say reuse was not recorded. The local confirmation explains when a missing file requires the author to run again.
- Six extended regressions failed before the fix. All 991 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- Headless Chrome resumed an isolated mission after a simulated reviewer failure. Only the reviewer ran again. The form showed one reused step and marked only the author. This verifies execution history, not model quality or user acceptance.

### Recovering a failed PowerPoint save — 18 December 2026

- The author step now stays open until the app saves the presentation and its review text. Recovery rebuilds a missing deck even when an older attempt marked the outline complete.
- Two regression cases reproduced the failure. All 991 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- An isolated API check interrupted composition, restarted the app and resumed the mission with simulated agents. The reviewer ran once after the rebuild. The download matched the reviewed hash and reopened with the expected body and speaker notes. Visual layout, live model judgment and user acceptance remain unverified.

### Interrupted Office validation — 18 December 2026

- Cancelling or timing out while building an edited file now leaves the author step unfinished. When older paired edit attempts lack a retained file, recovery reruns the author so the reviewer receives the resulting document text.
- Four Word and PowerPoint regression cases failed before the fix. All 989 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- An isolated API run stopped a Word design reuse mission during file validation. Resume ran the simulated author again and the reviewer once. The download matched the reviewed hash and reopened with the expected wording. Live model judgment and user acceptance remain unverified.

### Retry a single-author Office edit — 18 December 2026

- Failed, cancelled or interrupted Word and PowerPoint edits and design reuse missions can rerun the author on the original file. Retry preserves the previous attempt and applies existing source, permission, consent and retry limits.
- Four regression cases failed before the fix. All 985 tests, three JavaScript checks and the 80-file preflight passed afterward. Changed sources and duplicate recovery attempts were rejected.
- In headless Chrome, a simulated author first proposed unchanged text. Retry Office edit produced a download that reopened with the requested Word text. The original failure linked to the retry. Live model quality, desktop rendering and user acceptance remain unverified.

### Attachment sharing after changing a design — 18 December 2026

- The mission form now clears cloud attachment approval when the selected template, file mode or design-only treatment changes. Submission rechecks these settings. Changing only the length of a timed presentation preserves approval.
- Headless Chrome reproduced stale approval after switching file modes. With the fix, the local form cleared approval for mode changes and when composition or timed sections stopped excluding slide text. A duration change from 20 to 30 minutes retained approval.
- All 981 tests, three JavaScript checks and the 80-file preflight passed. The browser check used a synthetic template option. It did not send documents to a provider or establish user acceptance.

### Multi-file attachment recovery — 18 December 2026

- The picker now checks every file size before uploading and pauses new selections during upload. If parsing fails, the form reports how many files were attached and keeps successful uploads for retry.
- The regression reproduced a partial upload before the fix. All 980 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- Headless Chrome used the local app and real upload endpoint with synthetic files. An empty file blocked the batch before any upload. A malformed DOCX stopped the second batch after one of three files. Retrying the remaining valid file left both valid attachments visible. This check did not run inference or establish user acceptance.

### Recovering after required note revocation — 18 December 2026

- The mission form now refreshes note permissions after an HTTP 400 with required notes selected. A revoked selection remains visible until removed, then becomes disabled. The brief stays intact.
- The extended regression failed before the fix. All 979 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- Headless Chrome verified the actual form with simulated API responses. Separately, the app API blocked an archived synthetic note before inference and completed a retry without it using a simulated provider. Live model behavior and user acceptance remain unverified.

### Explicit Obsidian reference categories — 18 December 2026

- A reference stored in the preferences folder could enter unrelated missions and reserve reviewer space. An explicit category now takes precedence. References still qualify by keyword or explicit selection, and uncategorized legacy notes retain the folder default.
- Both regressions failed before the fix. All 979 tests, three JavaScript syntax checks and the 80-file preflight passed afterward.
- Four isolated app missions used one synthetic note and two simulated agents. Both agents received the preference, omitted it after reclassification as a reference, received it when restored and omitted it after archival. These checks cover context selection. Live model behavior and user acceptance remain unverified.

### Word text box editing and review — 18 December 2026

- An edit to a paragraph containing a text box could erase the box's text. Author input, replacement matching and new reviews now keep these texts separate. Previously reviewed files retain their original verification rules.
- Three regressions failed before the fix. All 977 tests, three JavaScript checks and the 80-file source preflight passed afterward.
- Isolated edit and design reuse missions with simulated authors and reviewers each returned HTTP 200. Both downloads matched their reviewed hashes and reopened with the changed heading and untouched box. Desktop rendering, live model judgment and user acceptance remain unverified.

### Word text box placeholders — 17 December 2026

- A nested text box could expand a literal `{{REQUEST}}` in generated text into the mission prompt. Placeholder export now processes each text node once and keeps markers within paragraph boundaries.
- Both regressions failed before the fix. All 974 tests, three JavaScript checks and the 80-file preflight passed afterward.
- An isolated app API check rejected a marker split across two paragraphs before inference (HTTP 400). With a simulated author, a valid DOCX download (HTTP 200) reopened with both literal markers and its original heading intact. Desktop Word rendering and user acceptance remain unverified.

### Unchanged Office edit proposals — 17 December 2026

- Word and PowerPoint missions now stop before review or export when every proposed replacement repeats the source. Mixed proposals still allow real changes, including spacing corrections.
- Six regression cases reproduced the defect. After the fix, 972 tests, three JavaScript syntax checks and the 80-file preflight passed.
- Eight isolated app API runs used simulated author responses across editing and design reuse. Four unchanged proposals blocked export. Four edited files reopened with the requested text and original HTTPS link. Live model quality, browser downloads and user acceptance remain unverified by these checks.

### PowerPoint slide order in editing and review — 17 December 2026

- Reversing ZIP entries reversed the slide text shown to an author. New PowerPoint edits and design reuse now follow the deck's slide order and pair each slide with its speaker notes during review. Older review records still verify against their original text order.
- The regression failed before the fix. All 965 tests, three JavaScript checks and the 80-file preflight passed afterward.
- In an isolated design reuse mission with simulated agents, slide 12 was moved to the front of the presentation. All 24 title and note entries matched the reopened download in order. The HTTP 200 download matched the reviewed hash and only slide12.xml changed. Visual layout, model judgment and user acceptance remain unverified.

### Multilingual PowerPoint speaker notes — 17 December 2026

- Escaped Unicode in a presentation outline could stop composition even when the actual slide text and notes fit review. The author now has up to 16,000 escaped characters for the manifest. The complete file text must still fit review. Opting into partial review retains the tighter raw draft limit.
- All 964 tests, three JavaScript checks and the 80-file preflight passed. Coverage includes complete output, partial review and oversized file text.
- Four isolated app missions used simulated responses and 8,500 to 11,500 characters of evidence. Three had previously stopped before review. All four downloads matched the reviewed hashes and reopened with the complete Chinese and English speaker notes. Live provider behavior, visual fidelity and user acceptance remain unverified.

### Shortening long Office paragraphs — 17 December 2026

- Two-agent edits could stop before review because the proposal repeated the original paragraph. Edit and design reuse authors now have the usual 16,000 escaped-character output limit. The complete edited file text still has to fit the reviewer allowance.
- Four regression cases failed before the fix. Six now cover valid shortening, oversized file text and oversized proposals across Word and PowerPoint. All 961 tests, three JavaScript checks and the 80-file preflight passed.
- In two isolated design reuse missions, simulated authors streamed 11,309-character proposals. The edited text fit the 7,903-character handoff allowance. Both HTTP 200 downloads matched their reviewed hashes and contained the requested replacement. Live model limits, rendered layout and user acceptance remain unverified.

### Timed outline review capacity — 17 December 2026

- Timed missions could reject a valid brief by combining author examples, reviewer instructions and app findings in one estimate. New missions and revisions now budget each role separately. The reviewer retains space for timing and layout checks, with additional space for citation findings when enabled.
- The long-profile regression failed before the fix. It now reaches review and still flags a 120-second overrun despite a simulated passing verdict. All 955 tests, three JavaScript checks and the 80-file preflight passed.
- Isolated app checks with simulated agents completed at 10,000, 10,500 and 11,000 evidence characters. Three larger cases stopped before inference. Four over-budget outlines completed revision within the 24,000-character guard. Acceptance remained unassessed. Live token limits and rendered appearance were outside these checks.

### Long author profiles in structured reviews — 17 December 2026

- Untimed reference missions and revisions could fail preflight because the app counted reviewer-only instructions against the author. Planning now uses the author's checklist and the reviewer's assessment schema separately.
- The new valid case failed before the fix. All 954 tests, three JavaScript checks and the 80-file preflight passed afterward.
- Isolated app checks used a 3,000-character author profile and 6,000-character brief. Both 11,500- and 12,000-character evidence samples reached review. Larger 12,500- and 13,000-character samples stopped before inference. Four simulated fail-then-revise workflows completed within 24,000 characters per call. Acceptance remained unassessed. Timed outlines and live provider limits were outside this check.

### Two-agent Office review capacity — 17 December 2026

- A long brief with 11,500 characters of connector evidence was rejected before either agent ran. Office preflight now counts the author's edit instructions and the reviewer's assessment instructions separately for new missions and revisions.
- Four Word and PowerPoint edit and design reuse regressions failed before the fix. All 952 tests, three JavaScript checks and the 80-file preflight passed afterward.
- Isolated app checks with simulated agents used 21,272 characters for the author and 22,471 for the reviewer in each format. Both downloads matched the reviewed hashes and retained the citation. Increasing evidence to 13,000 characters still triggered HTTP 400 before inference. Live provider capacity, layout and user acceptance remain unverified.

### Office instructions and the context limit — 17 December 2026

- A single-agent Word edit sent 24,426 characters through a simulated provider because the app appended editing instructions after checking the 24,000-character limit. Solo preflight now accounts for those instructions. Author note selection and the final check include them in edit and design reuse modes.
- Four regression cases failed before the fix. All 948 tests, three JavaScript checks and the 80-file preflight passed afterward.
- In isolated Word and PowerPoint missions, both 23,926-character requests produced HTTP 200 downloads. Both oversized requests returned HTTP 400 before mission creation or inference. These tests used simulated output. Provider token capacity and user acceptance remain unverified.

### Single-agent Office export readiness — 17 December 2026

- A malformed single-agent proposal could show as completed until download failed. Edit and design reuse missions now build the Office file before reporting success. Invalid proposals remain available for inspection. Solo downloads still regenerate the file and carry no peer review.
- Four duplicate-key regression cases failed before the fix. All 944 tests, three JavaScript checks and the 80-file preflight passed afterward.
- Eight isolated app runs used simulated responses across Word and PowerPoint in both modes. Four missing-target proposals failed and returned HTTP 400 on download. Four valid downloads returned HTTP 200 and reopened with the replacement and original citation destination intact. Acceptance remained unassessed. Model quality and rendered layout were not tested.

### Repeated citation labels — 17 December 2026

- Two links with identical wording and distinct destinations lost their labels during surrounding edits in both DOCX and PPTX. The app now preserves their original order when forward and backward matching agree on every position.
- Both regressions failed before the fix. All 940 tests, three JavaScript checks and the 80-file preflight passed. An independent enumeration of 55,080 short text and label combinations agreed with the matching logic.
- Two isolated app missions with simulated authors and reviewers produced HTTP 200 downloads matching the reviewed hashes. Both reopened files retained the two distinct destinations in order. Only the document body or first slide XML changed.
- Ambiguous matches still use the earlier paragraph edit behavior. Visual fidelity and user acceptance remain unverified.

### Citations inside rewritten paragraphs — 17 December 2026

- Editing both sides of an unchanged link could leave its clickable label empty. Exact Word and PowerPoint edits now update the intervening prose separately when citation labels are unique and remain in order.
- Both new two-link cases failed before the fix. All 934 tests, three JavaScript checks and the 80-file preflight passed afterward.
- In two isolated app missions with simulated authors and reviewers, reopened downloads retained the interior citation and bold ending. Both returned HTTP 200 and matched their reviewed hashes. Only the document body or first slide XML changed.
- Repeated, renamed or reordered labels fall back to the existing paragraph edit behavior. Rendered fidelity and user acceptance remain unverified.

### Citations beside exact paragraph edits — 16 December 2026

- Editing a phrase after a citation moved the entire paragraph into the link. Word and PowerPoint edits now retain unchanged prefixes and suffixes in their original runs. Insertions between a plain run and a linked run use the plain side.
- Six regression cases reproduced the failure. A seventh covers insertion before a citation. All 932 tests, three JavaScript checks and the 80-file preflight passed.
- Two isolated app missions with simulated authors and reviewers returned HTTP 200 downloads matching their reviewed hashes. Both retained the citation label and bold ending. Only the document body or first slide XML changed. Acceptance remained unassessed.
- Replacement text inherits the first changed run's style. Formatting inside a rewritten span and rendered layout remain unverified.

### Citation links beside template placeholders — 16 December 2026

- In both DOCX and PPTX, a leading citation could incorrectly absorb the entire paragraph when filling a placeholder. Replacement now touches only the marker runs, keeps surrounding formatting and leaves marker-like text in the response literal.
- Isolated upload, mission and download checks with simulated output returned HTTP 200 for both formats. Reopening each file confirmed that only the citation was linked. Only the document body or first slide XML changed in each package.
- These checks cover placeholder exports. Exact-paragraph editing, rendered layout and user acceptance are separate.

### Short preferences in long missions — 16 December 2026

- A single short preference could still trigger HTTP 400 because planning reserved the full 2,048 characters. New missions and revisions now measure matching optional notes including JSON escaping and separators, up to the existing cap. Required notes still count in full.
- A synthetic app run with two shared preferences, an 11,977-character attachment and a 5,007-character brief reached all four simulated agents at full output allowance. Every call contained both preferences and source markers. The largest request used 23,854 characters.
- All 923 tests, three JavaScript checks and the 80-file preflight passed. Execution completed with acceptance unassessed. Optional notes beyond the reserve still depend on available space.

### Unrelated shared notes and long missions — 16 December 2026

- An unrelated shared reference triggered a 2,048-character reservation and blocked a four-agent mission with HTTP 400. New missions and revisions now reserve optional space per section for permitted preferences or keyword matches in the brief, scope or criteria.
- An isolated app check with a 5,007-character brief and an 11,977-character text attachment returned HTTP 200. All four simulated calls received both source markers, selected no notes and used at most 22,653 characters. Execution completed and acceptance remained unassessed.
- All 921 tests, three JavaScript checks and the 80-file preflight passed. Matching notes still require space and actual provider token capacity varies.

### Mixed partial and completed handoffs — 16 December 2026

- Three- and four-agent missions with a large reference could stop before the last reviewer. Planning now counts the incomplete-output warning once and reserves the longer completed status for the other handoffs.
- Three isolated app runs uploaded a synthetic 11,986-character text attachment and varied which of the first three agents stopped early. With simulated provider streams, both source markers reached every agent and each final request used 23,998 of 24,000 characters.
- All three missions reported `completed_with_issues` and `not_assessed`. This verifies delivery under the character limit. Provider token limits, review quality and user acceptance remain separate.

### Matching reviewed text to Office files — 16 December 2026

- Reviewed export, inspection and recovery now extract text from the retained file using the original speaker-note setting and compare it with the review record. Previously, consistent review records could describe text absent from the file.
- Four Word and PowerPoint template cases reproduced the mismatch. After reopening isolated app databases, valid downloads and inspection returned identical bytes with intact ZIP packages and citation links. Mismatched records returned HTTP 400 on export and 409 on inspection without inference.
- All 917 tests, three JavaScript checks and the 80-file preflight passed. These checks cover text and package consistency. Visual layout and user acceptance remain open.

### Reviewed Office export integrity — 16 December 2026

- Reviewed Word and PowerPoint exports now revalidate the retained assessment against the artifact text and check both original agents, completion, revision and stored findings. A cached pass previously allowed export after the raw review was lost.
- Four template scenarios reproduced the defect. Isolated app checks with simulated providers rejected seven inconsistent histories per format. Reopening each valid mission returned identical bytes with intact ZIP packages and citation links, without further inference.
- All 917 tests, three JavaScript checks and the 80-file preflight passed. Revalidation cannot establish factual accuracy, visual fidelity or user acceptance.

### Note history for assembled presentation reviews — 16 December 2026

- Both reviewers now retain the selection method, permitted count, selected note titles, categories, source paths and revision hashes. Demo markers take precedence over preference labels. Older records omit unknown totals.
- Automatic and explicit review tests both reproduced missing metadata before the fix. In isolated app runs with synthetic notes and simulated providers, Node executed the served controls and verified the correct title, hash, selection method and one of two permitted notes for all four assessments.
- All 917 tests, three JavaScript checks and the 80-file preflight passed. Browser rendering and broader relevance remain unverified. No acceptance status changed.

### Revising an incomplete outline — 16 December 2026

- Revision feedback now tells the author when the previous draft reached its output limit and asks for a complete replacement within the allowance. The fresh reviewer receives the replacement without the truncated draft or recovery instructions.
- An isolated app regression with simulated providers reproduced the missing warning. After revision, the original stayed unchanged and blocked for export. The replacement PPTX passed ZIP integrity checks, matched the reviewed SHA-256 and contained the expected one-slide body without the partial marker.
- All 916 tests, three JavaScript checks and the 80-file source preflight passed. Live revision quality and visual layout remain unverified. User acceptance stayed unassessed.

### Incomplete PowerPoint outlines — 16 December 2026

- Composition now waits for a completed author step. With explicit partial review enabled, the reviewer receives the retained text even if the outline cannot be parsed. A parseable but incomplete outline also produces no file.
- Both opt-in cases failed before the fix. The regressions now verify retained output, rejection of an unsupported reviewer pass, blocked export and no reviewer call without opt-in.
- An isolated ten-slide mission capped local Qwen 3.8 27B at 512 output tokens. It retained 2,671 characters with `output_limit`. Granite 4.1 30B completed review and requested revision. The mission finished with issues, acceptance remained unassessed, no artifact existed and PPTX export returned HTTP 400. This verifies handoff only. All 915 tests, three JavaScript checks and the 80-file preflight passed.

### Review space for long briefs — 16 December 2026

- Mission and revision planning no longer reserve 2,048 characters for automatic notes when the downstream Bulter cannot use any. Unknown eligibility retains the reserve. The 24,000-character guard and required-note checks remain in force.
- A four-agent regression reproduced a rejected brief before the fix. A separate isolated upload with 11,992 characters and a 5,007-character brief completed four simulated calls with the full source present each time. The largest context measured 22,663 characters. Acceptance remained `not_assessed`.
- All 912 tests, three JavaScript syntax checks and the 80-file preflight passed. The oversized case still failed before inference. These measurements do not establish provider token capacity or live model quality.

### Automatic note relevance — 16 December 2026

- Generated output limits and review instructions could select unrelated notes. Ranking now uses the brief, current section and user criteria. Whole-artifact review considers all section scopes. The full model prompt still counts toward context limits.
- A two-section regression failed before the fix. It now verifies the correct notes across four calls. Both assembled-artifact reviewers also excluded a note matching only generated guidance.
- In an isolated local mission, Qwen 3.8 27B and Granite 4.1 30B selected only the relevant synthetic note. Both completed, the reviewer returned `criteria_pass` and user acceptance stayed `not_assessed`. All 910 tests, three JavaScript syntax checks and the 80-file preflight passed. Keyword matching can still miss synonyms.

### Demo notes in automatic retrieval — 15 December 2026

- Automatic selection now ignores exact demo markers regardless of case and surrounding whitespace. The required-note picker identifies these notes as explicit selection only. Similar source names such as `demo-team` remain eligible.
- The regression reproduced unintended selection before the fix and verified both automatic exclusion and permitted explicit use afterward. In an isolated local mission with synthetic Obsidian notes, Qwen 3.8 27B and Granite 4.1 30B both selected only the ordinary preference. Both steps completed, the reviewer returned `criteria_pass` and user acceptance remained `not_assessed`.
- All 909 tests, three JavaScript syntax checks and the 80-file preflight passed. This verifies marker handling only. Broader retrieval relevance and rendered browser behavior remain open.

### Stale team approvals across tabs — 15 December 2026

- The composer sends the ordered Bulter IDs, providers and models shown at approval. Mission admission compares them with the saved team before provider checks. A mismatch returns HTTP 412, clears approvals and refreshes the composer without retrying the request.
- An isolated app rejected a stale submission generated by the served JavaScript after a synthetic model change. No mission or model call occurred. Node also simulated the 412 response and verified one refresh and cleared consent. Regressions cover changed model, provider, order and removal, plus a successful refreshed submission.
- All 908 tests, three JavaScript syntax checks and the 80-file source preflight passed. Older API clients that omit the optional team snapshot retain their previous behavior. Browser rendering was not tested.

### Mission approvals after team changes — 15 December 2026

- The composer clears cloud sharing, attachment sharing and incomplete-draft review approvals when the selected Bulters, their order, provider or model changes. Refreshing unchanged selections and editing unselected Bulters preserve approvals.
- The new regression failed before the change and passed afterward. An isolated app check ran the served JavaScript in Node against dashboard snapshots before and after a synthetic model edit. All three approvals cleared and the API rejected the unapproved mission with HTTP 400 before generation. No live provider calls or saved user assignments were involved.
- All 905 tests, three JavaScript syntax checks and the 80-file source preflight passed. This covers changes observed by the composer. Concurrent edits in another tab before refresh and rendered browser interaction remain unverified.

### Finding resumed missions — 15 December 2026

- Failed or interrupted missions with an existing retry now link directly to the next attempt. Follow-ups link to their immediate predecessor, which can itself be a retry. Navigation uses recorded IDs and starts no new calls.
- Isolated restart tests with simulated providers verified both failed and interrupted recovery. Node ran the served navigation code against dashboard responses and opened each pair in both directions. Extended regressions cover three attempts, unrelated reviews and stale links. All 904 tests, three JavaScript syntax checks and the 80-file source preflight passed. Browser rendering and live provider recovery remain unverified in this check.

### Recovery from section artifact reviews — 15 December 2026

- The workspace links back to the source mission and opens an existing recovery attempt instead of offering a duplicate revision. Invalid or incomplete assessments, missing findings and exhausted limits now show guidance. The server still verifies raw evidence and permissions before revision.
- An isolated application run with simulated providers exercised section creation, artifact review and revision. Node executed the served controls against dashboard responses before and after revision. The action changed from revision to opening the existing attempt, and the API refused a duplicate. Browser rendering, live model accuracy and user acceptance remain unverified in this check.
- Release checks passed with 904 tests, three JavaScript syntax checks and 80 source files.

### Section review attempt limit — 15 December 2026

- The workspace now explains the three-attempt limit instead of offering a fourth local artifact review that the API rejects. Inspection and evidence downloads remain available.
- An isolated app check executed served JavaScript in Node against synthetic dashboard state. The review action remained after one and two attempts and changed to guidance after three, including failed and cancelled attempts. The API regression confirmed rejection before model calls. No browser rendering or model accuracy claim is implied.
- Release checks passed with 903 tests, three JavaScript syntax checks and 80 source files.

### Reviewed prose drafts — 15 December 2026

- Authors now receive a text checklist with stable criterion IDs and direct prose guidance. Reviewers retain their JSON criteria and evidence checks. No draft is rewritten after generation.
- Repeating the isolated local workshop mission with Qwen 3.8 27B and Granite 4.1 30B produced one plain sentence without a JSON wrapper. Both steps completed, the reviewer returned `criteria_pass` and user acceptance remained `not_assessed`. This example does not guarantee format compliance for other prompts.
- Release checks passed with 902 tests, three JavaScript syntax checks and 80 source files.

### Local reviewer selection — 15 December 2026

- Check connections now recommends Granite 4.2 30B when Ollama lists it for chat, then Granite 4.1 30B if available. Saved assignments stay unchanged. Regression cases cover both versions, non-chat inventory, an empty catalog and disconnection.
- Release checks passed with 901 tests, three JavaScript syntax checks and 80 source files. An isolated app mission with local Qwen 3.8 27B and Granite 4.1 30B completed. The draft correctly described the pending workshop without inventing a date or owner, but used a JSON wrapper. The reviewer returned `criteria_pass`. User acceptance remains `not_assessed`. Granite 4.2 selection was tested with a simulated catalog only.

### Daily usability: distinguish template output from response exports — 12 December 2026

- Completed single-agent template workflows offered generic Download Word/PowerPoint alongside Download using the source. The generic exporter wraps the final response in a new report: for exact edits that response is replacement JSON, and for placeholders it does not preserve the source layout. Those generic controls are now omitted for explicit edit/design-reuse/placeholder missions with a selected template. The source-preserving download remains available. Reference-mode and ordinary drafting downloads are unchanged; backend API behavior remains unchanged.
- Added executable JavaScript coverage for ordinary/reference output, all three template modes, incomplete/unresolved statuses and structured/section restrictions. Release gate passed 900 tests, three JavaScript syntax checks and 80 allowlisted source files, including existing real Office edit/export API cases; existing Starlette/httpx warning remains. Reviewed the diff and confirmed the running local console serves the predicate. Browser rendering of this specific control combination remains unverified.
- No model calls or runtime edits. This removes a misleading route to a report of edit instructions, not the underlying JSON inspection capability. No acceptance criteria closed, private publication, merge or release.

### Daily usability: template download availability — 12 December 2026

- Found a concrete UI/API mismatch: completed section or structured draft-only missions with a selected template displayed Download using that template, although the export endpoint rejects them until a reviewed artifact exists. The attachment panel now omits that unavailable action. Ordinary template output and completed retained Office artifacts keep their existing download path; section artifact review uses its dedicated exact-file download control.
- Added an executable JavaScript regression covering ordinary template output, section/structured draft rejection, retained reviewed artifacts, unfinished/unresolved missions, dedicated section-review scope and missing templates. Existing backend validation is unchanged. Reviewed the source diff and confirmed the running local app serves the guard; rendered browser interaction for these combinations was not repeated.
- Release gate: 899 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. No model calls, runtime changes or private publication. This prevents an offered download that cannot succeed; it does not resolve presentation semantics or broaden acceptance. All unresolved criteria stay open; no merge or release.

### Daily-use handover — 12 December 2026

The local version can be used now for the bounded workflows below, with human review of outputs. These are the independently exercised paths; they are not a claim that every feature or open issue has passed acceptance. The console health endpoint responded successfully on 12 December. Open http://127.0.0.1:8765 on this Mac; if stopped, run `zsh scripts/run.sh` from the project folder. Startup is manual, not a persistent login service.

| Work to do now | App route | Evidence and practical boundary |
| --- | --- | --- |
| Draft a short email or planning note | Bulters → Start a mission → brief → Start mission; open the saved result and Download Word | Actual local drafting and browser download exercised; nothing is sent by generating a draft. Verify facts before use. |
| Apply an explicit writing preference | Choose permitted Required notes before starting; add a second Bulter for a handoff | Local two-agent synthetic preference and demo exclusion verified. This is not proof of universal retrieval or reviewer accuracy. |
| Summarize a specific public source | Connectors → explicit public HTTPS retrieval → select evidence for a mission | One official plain-text source summarized and exported. Oversized pages can be rejected; automatic source discovery and comprehensive comparative research are not established. |
| Make a precise Word or PowerPoint text edit | Files & photos → Edit existing document or slides → select source; supply exact replacement and review criteria for two agents | Synthetic DOCX/PPTX edits, exact reviewed-byte exports, retained citation links and single-page/slide rendering verified. Complex templates, lengthy replacements and source-font fidelity remain unverified. |

Model PASS, successful execution and user acceptance remain separate. Complex presentation branch logic and reviewer false positives remain known limitations; inspect claims, flows and layouts yourself before work use. Email/calendar/Telegram actions have explicit preview/confirmation controls, but live account actions were not validated by the daily-use checks above. Do not treat a drafted reminder as a scheduled reminder. Paid-provider use still requires mission consent.

This handover consolidates the evidence below rather than adding another feature or requiring all model mistakes to be eliminated first. Fresh release checks passed 898 tests, three JavaScript syntax checks and the 80-file source gate; the existing Starlette/httpx warning remains. No redundant unit tests were added for this documentation-only slice. Background work remains limited to identified issues and feasible validation; no merge, release or acceptance closure is implied. No runtime data or customer materials are included.

### Daily usability: rendered reviewed Word edit — 6 December 2026

- Re-exported the prior isolated synthetic Word-edit mission through the authenticated application endpoint. HTTP 200 bytes matched both the mission and reviewer artifact hash. Converted that exact DOCX to a local PDF with a fresh LibreOffice profile, then rasterized and inspected its single page. No document was rebuilt outside the app and no new inference was requested.
- The full requested replacement, Review owner and due date are not assigned., is visible without observed clipping or overlap. Independent PDF extraction found the exact text and the retained synthetic HTTPS citation target. The hyperlink remains active in PDF metadata although the fixture's text has plain black styling. Rendered font is Caladea-Regular; source-font fidelity is not established.
- This completes the narrow rendered check for the earlier simple Word replacement, not complex tables, long replacements or arbitrary customer templates. Acceptance remains not_assessed. Private render evidence stays local; remaining browser/research and broader artifact acceptance stays open. Validation-only slice without redundant tests or production changes; no paid calls, private publication, merge/release or issue closure.

- Release gate rerun: 898 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx deprecation warning remains.

### Daily usability: rendered reviewed PowerPoint edit — 6 December 2026

- Re-exported the prior isolated synthetic PowerPoint-edit mission through the authenticated application endpoint. HTTP 200 output matched the artifact hash retained by the mission and reviewer. Rendered those exact bytes with the existing local hash-verifying renderer; no replacement deck was created outside the app and no further model calls were made.
- Inspected the single rendered slide: the requested Scope review pending. text is visible as a blue underlined link, with no observed clipping or overlap. PDF extraction found its complete text without missing fragments or glyph warnings; independently checked that the PDF hyperlink retained the synthetic HTTPS citation target. The renderer used Carlito, so this is not a source-font-fidelity claim. The generated report's pending visual-inspection field is unchanged; this paragraph records the separate inspection.
- This closes the narrow rendered check for the earlier simple text replacement, not arbitrary templates, long replacements or complete presentation semantics. User acceptance remains not_assessed. Local PDF/PNG/report and runtime records remain private. Broader Office/browser/research acceptance limitations stay open.
- Release gate rerun: 898 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Validation-only slice without redundant tests or production changes; no paid calls, private publication, merge/release or issue closure.

### Daily usability: reject stale history activation — 6 December 2026

- Inspection found that the missing-result guard in history activation depended on a hidden panel, but renderDetail does not hide the panel when the selected mission is absent. A missing/stale identifier could therefore clear the current result and move focus to an empty panel. Activation now verifies the identifier against the current mission list before changing selection or rendering.
- Strengthened the existing executable JavaScript regression: missing identifiers and a retained callback after list removal preserve selection/render/focus/scroll counts; valid selection, passive refresh and hidden-panel behavior remain covered. The revised regression failed before the fix and passed afterward. This is a defensive navigation edge case, not evidence of mission data loss or a newly observed user incident.
- Release gate: 898 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Reviewed the diff and confirmed the running local app serves the guard. No new browser race reproduction, model calls or runtime edits. Remaining acceptance stays open; no private publication, merge or release.

### Daily usability: browser navigation validation — 6 December 2026

- Opened the running loopback console in a fresh background browser tab. The dashboard loaded and the private-memory assistant's Start a mission action opened the composer with that assistant selected. The 124 unavailable notes were collapsed by default; opening the native disclosure exposed 124 disabled inputs, and closing it hid them again. No note permissions or selections were changed.
- Opened the existing synthetic daily-use email result from mission history. Keyboard focus moved to the mission-detail panel. After smooth scrolling settled, its top was at the viewport top; visual inspection showed the full email, export controls, completed execution and separate unassessed acceptance message without clipping. This verifies the previously pending browser path for collapsed notes and explicit history navigation.
- No mission was submitted and no model calls or runtime records were changed. Polling-time disclosure preservation remains covered by the executable UI regression, not a new running-mission browser check. This does not establish all keyboard flows, responsive layouts, Office rendering, representative research or general model-review accuracy. Existing unresolved acceptance criteria remain open.
- Release gate: 898 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx deprecation warning remains. Validation-only slice; no redundant unit test or production change. No private notes, runtime records or screenshots are published; no paid calls, merge or release.

### Daily usability: reviewed PowerPoint text edit — 6 December 2026

- Exercised the actual application upload/edit/review/export API path on a synthetic one-slide PowerPoint with a safe HTTPS citation link. Two local Qwen calls completed. The author made the requested exact replacement and the reviewer returned criteria_pass bound to the generated artifact; acceptance remained not_assessed.
- Independently checked that export returned HTTP 200 (27,718 bytes), the exported hash equals both mission and reviewer artifact hashes, and the extracted slide text is exactly the requested replacement. ZIP member sets are identical; only ppt/slides/slide1.xml changed. The citation relationship, masters, layouts and every other package member are byte-identical to the source.
- This extends the prior Word validation to PowerPoint text edits. It does not establish arbitrary slide redesign, long-text fit, rendered fidelity or general semantic review. As in the Word trial, reviewer evidence quoted the serialized projection; independent exact-text/package comparisons establish this narrow result. Browser and rendered visual checks remain open.
- Release gate: 898 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Validation-only slice without redundant tests or production changes. Two local calls, no paid calls, personal/customer data, merge/release or issue closure. Scratch mission data retained locally only.

### Daily usability: local reviewed Office edit — 5 December 2026

- Ran the actual application attachment/edit/review/export API path in an isolated database with a synthetic Word document containing a safe HTTPS citation link. Two local Qwen calls completed: the author proposed the exact requested paragraph replacement and the reviewer passed its exact-text criterion. Acceptance remained not_assessed; no existing user mission or customer template was used.
- Independently verified exported text equals the requested replacement, exported bytes match the mission artifact SHA-256, and the reviewer is bound to that same hash. ZIP member sets match the input; only word/document.xml changed. The citation relationship and every other package part remained byte-identical. Export returned HTTP 200.
- The review quoted the serialized artifact projection rather than just the paragraph; the current Office edit review accepted that exact projection evidence. This test establishes the requested simple replacement and artifact binding by independent comparison, not broader reviewer quality or arbitrary template/layout fidelity. Browser controls and rendered Word layout were not assessed.
- Release gate: 898 tests, three JavaScript checks and 80 allowlisted files pass, with the existing Starlette/httpx warning. Validation-only slice; no redundant regression or production change. Two local calls, no paid calls, private publication, merge/release or issue closure. Remaining recorded acceptance gaps stay open.

### Daily usability: explicit public-source summary and export — 5 December 2026

- Exercised the real application connector in an isolated database. The RFC 5280 HTML information page was rejected with HTTP 400 for exceeding the 256 KiB response limit; no inference followed that failed retrieval. Kept the limit intact. This documents a real source-size limitation, not a successful research run on that page.
- A separate request for the official RFC 2119 plain-text document succeeded, retaining all 4,723 characters without truncation and recording public HTTPS/static-text provenance. Selected that evidence in a local Qwen mission. The mission completed with acceptance not_assessed and produced a concise summary of MUST, SHOULD and MAY, identified the source URL/retrieval date, disclaimed product-compliance proof and stated that no other sources were searched. Independent reading found the requested distinctions present; no claim of autonomous research or comprehensive standards analysis is made.
- Application Word export returned HTTP 200 (37,320 bytes) with valid ZIP integrity. This verifies explicit public retrieval, evidence selection, local summarization and export together on one short primary source. Browser interaction, Word visual layout and representative multi-source comparative research remain unverified. Existing personal data/configuration were untouched; private scratch evidence was not published.
- Release gate: 898 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Validation-only slice, one local model call, no redundant tests or production changes. No paid calls, merge/release or issue closure.

### Daily usability: local preference-to-Word workflow — 5 December 2026

- Ran an isolated application API mission with two real local Qwen calls: author followed by reviewer, a pinned synthetic writing preference, and an unrelated demo note. The brief asked for a planning summary with an unassigned owner/date. Both steps completed and retained only the selected note ID with its exact revision provenance; acceptance remained not_assessed. No existing user mission, personal memory or provider configuration was modified.
- Independently read both outputs: each used Decision and Next action headings, stayed under 100 words, preserved the supplied review-before-workshop sequence and did not invent an owner/date. The reviewer added a short review preamble before the final draft; this is usable review output but not a clean final-only response. Neither output contained the demo marker. This validates this synthetic preference handoff, not universal personalization or model-review accuracy.
- Word export through the application returned HTTP 200 (37,100 bytes); ZIP integrity passed and the generated Decision text was present in document XML. This checks generation, handoff, persisted provenance and export together, not visual Word layout or browser controls. Private scratch evidence retained locally; no raw mission data published.
- Release gate rerun: 898 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Validation-only slice with no production changes or redundant regression tests. Remaining browser, representative research and complex presentation acceptance gaps remain open. Two local calls, no paid calls, merge/release or issue closure.

### Daily usability: preserve note disclosure during refresh — 5 December 2026

- Follow-up inspection found the running-mission 1.2-second refresh rebuilds the required-note picker, closing the new unavailable-notes disclosure while it is being read. Rendering now preserves its current open/closed state, while initial render remains collapsed. Permission and selection checks are unchanged.
- Extended the existing executable UI regression to open, refresh, close and refresh the disclosure. Release gate passes 898 tests, three JavaScript checks and 80 allowlisted files, with the existing Starlette/httpx warning. Confirmed the running local app serves the new code; actual browser rendering remains unverified. No additional model calls or runtime data changes.
- Scope remains everyday usability. Other recorded acceptance gaps remain open; no paid calls, private publication, merge/release or issue closure.

### Daily usability: opening saved results — 5 December 2026

- Saved mission activation previously rendered the result below the composer/activity list without moving to it. With long briefs and many notes, an activation could appear to do nothing. Explicit history selection now focuses and scrolls to the result panel. Passive refresh still renders in place; missing/hidden details do not receive focus. No saved mission or model output is changed.
- Added an executable JavaScript regression exercising the real history-button callback, selected ID, result focus/scroll, passive refresh and hidden-panel guard. Release checks pass: 898 tests, three JavaScript syntax checks and 80 allowlisted files, with the existing Starlette/httpx warning. Confirmed the running loopback application serves the new handler. Browser visual/keyboard validation remains pending; handler tests do not establish rendered acceptance.
- This is a bounded daily-use navigation fix. Remaining semantic/research/personalization validation stays open. No model calls, paid calls, private publication, merge/release or issue closure.

### Daily usability: unavailable note list — 5 December 2026

- The observed daily-use mission composer showed 124 disabled note rows for a private-memory assistant, pushing subsequent controls far below the brief. Unavailable, unselected notes now sit inside a collapsed native disclosure with a count. Eligible notes remain selectable; selected but revoked notes stay visible and removable. Backend permissions and selected-note semantics are unchanged.
- Added an executable JavaScript regression with 124 unavailable notes, a permitted private note, a revoked selected note, deselection and switching to shared-memory access. Release checks pass: 897 tests, three JavaScript syntax checks and 80 allowlisted files; existing Starlette/httpx warning remains. No model calls needed. This validates UI construction and interaction handlers, not rendered visual acceptance.
- The loopback service was stopped again; restored it as a detached process using the existing run script and confirmed the updated static application code is served. No persistent login/startup configuration was installed. Browser visual verification remains pending; broader presentation/research/personalization limitations remain open. No paid calls, runtime publication, merge/release or issue closure.

### Objective and release policy

### Current delivery priority — 2 December 2026

- Carter requests a usable local version for daily work now, with identified issues remediated on weekends rather than blocking all use. Preserve functional drafting, source-based work, permitted memory, review and export paths; prioritize concrete usage blockers over new features or exhaustive model-semantic checks.
- Background remediation is scheduled Saturday and Sunday at 00:00, 04:00, 08:00, 12:00, 16:00 and 20:00 Singapore time. Keep existing draft-branch, privacy, consent and no-merge/no-release constraints. Model agreement remains separate from human acceptance.
- The local service was stopped and was restarted through scripts/run.sh. The actual browser console loaded existing agents and mission setup. A synthetic everyday drafting mission completed using a local model; its output met the short email brief. Browser Word download succeeded, and package integrity plus presence of the generated draft were independently checked. No message was sent and no paid call was made.
- This establishes current console access and basic drafting/export usability, not verification of every workflow. The existing 896-test gate and prior artifact checks remain supporting evidence. Complex presentation semantics, broader browser/research/personalization checks remain open; these limitations must be visible rather than described as resolved. Start the local app with `zsh scripts/run.sh` if it is stopped, then open `http://127.0.0.1:8765`.

### Original remediation objective

Deliver a trustworthy local author/reviewer workflow that can eventually create and validate a template-based presentation. A successful model call, model agreement and a user-accepted deliverable are different outcomes. Keep them separate in storage, UI and release claims.

The initial acceptance exercise failed despite passing unit tests. Failures included unsupported team/template combinations, output exhaustion before review, incorrect arithmetic, unsupported citations, irrelevant demo memory and missing rendered artifacts. Reproduce these with synthetic fixtures; never publish the original customer template, personal notes or mission database.

Assumptions: one local user, one worker, explicit cloud consent, no automatic paid retries. Enterprise hosting, tenant isolation and authentication are separate workstreams and are not implied by this roadmap.

### Prioritized delivery pipeline

| Order / issue | Priority | Work package and dependencies | Acceptance gate | Status |
| --- | --- | --- | --- | --- |
| REL-001 | P0 | Classify output exhaustion; explicit incomplete-draft handoff; preserve partial evidence; distinguish execution from acceptance | Opt-in reviewer receives flagged partial output; default still stops; interrupted runs never become accepted artifacts; provider budgets honoured | Implemented and pushed; regression and bounded local-model checks pass; final acceptance open |
| REL-002 | P0 | Context budgeting and resumable per-section generation, after REL-001 | Large synthetic template + draft reaches review without dropping evidence; bounded continuation, cancellation and restart recovery; no automatic paid retry | Section budgets, recovery and revision implemented; six-slide local path verified; large-feedback context limit remains |
| REV-001 | P0 | Structured per-agent review records and acceptance criteria, after REL-001 | Store agent identity independently of generated headings; parse criterion result/evidence; invalid or missing fields cannot pass; `completed` never implies `accepted` | Structured draft and dual artifact assessments implemented; hash-bound export verified; user acceptance separate |
| REV-002 | P0 | Deterministic checks and bounded author/reviewer revision rounds, after REL-002 and REV-001 | Code totals slide durations and checks artifact existence; two-agent loop stops on acceptance, limits or unresolved disagreement; 27 + 5 fails a 30-minute budget | Exact timing/count checks and explicit bounded revision implemented; automatic convergence not guaranteed |
| MEM-001 | P0 | Explicit mission memory selection and visible provenance | Users can select approved preference notes within existing access policy; demo notes do not silently become personal requirements; selected hashes preserved; oversized selections rejected clearly | Required notes, provenance and per-call checks implemented; synthetic local path verified; actual preference suitability pending |
| EVD-001 | P1 | Source register and bounded research evidence | Every factual claim links to retained source ID, retrieval date and scope; invented source IDs rejected; missing support remains unverified; browsing assistance identified honestly | Explicit HTTPS retrieval, excerpts and exact quotations implemented; autonomous discovery and full research coverage missing |
| ART-001 | P1 | Office capability preflight and safe relationship handling | Unsupported edits rejected before inference; allow only validated citation hyperlink relationships while rejecting external templates/objects and unsafe targets; template fidelity tests pass | Safe edits, citations and template theme/master reuse implemented; arbitrary sample-layout reproduction excluded |
| ART-002 | P1 | Structured slide manifest, template-aware composition, diagrams/images and speaker notes, after EVD-001 and ART-001 | Synthetic reference design preserved; new visuals actually exist; text editable; explicit picture provenance; no placeholder contact information | Editable flows, selected pictures, notes and section composition implemented; six-page layout inspected |
| ART-003 | P1 | Render and inspect every slide, after ART-002 | Inspect clipping, readability, missing assets and template fidelity; artifact hash and validation report bind reviews to the exact output | Hash-bound rendering and independent text diagnostics implemented; observed overlap fixed; visual review remains necessary |
| QA-001 | P0 throughout | Synthetic integration tests, clean-install smoke tests and source-only release checks | Tests, JS syntax, allowlist/secret-pattern checks pass; no private runtime data; known limits documented | Release gate and fresh dependency installation verified; isolated source bootstrap covered; hosted CI and remaining browser checks pending |
| UAT-001 | Release gate | Replay national-wallet scenario after previous gates | Complete, sourced visual deck; verified ≤30-minute schedule; two actual agent review records; no unsupported claims; final user acceptance recorded separately | Narrow six-slide path passes; full brief, actual personalization and remaining UI validation pending before consolidated review |

### Milestones and proposed pull requests

1. **Execution reliability:** REL-001, then REL-002. First PR covers typed provider errors, bounded partial handoff, UI disclosure and synthetic regressions. Second covers context reservation and resumable sections.
2. **Review integrity:** REV-001, MEM-001, then REV-002. Use structured data and deterministic validators; prompt changes alone cannot enforce factual accuracy or consent.
3. **Artifact delivery:** EVD-001 and ART-001, followed by ART-002 and ART-003. Keep text-only exports labelled as response exports until actual composition exists.
4. **Release candidate:** clean-install check, local-model UAT, packaging inspection, independent human review and release notes. Publish only after the original end-to-end scenario passes or clearly label the narrower supported scope.

Do not promise delivery dates before each package is estimated against a concrete design and test fixture. Each issue should record problem, scope, exclusions, dependencies, acceptance tests and evidence links.

### REL-002 design and test contract

- Preflight the source, instructions, selected memories and reserved handoff budget before the first model request. Distinguish the current character guard from a model's token context limit; do not claim character counts are token counts.
- Introduce a per-section work item with an immutable source revision, section ID, draft revision, provider outcome and review state. Never overwrite a prior draft when revising it.
- Generate and review bounded sections rather than forcing an entire slide deck through one output window. A completion checklist must identify every required section and its missing evidence.
- Permit an explicit resume action from a retained checkpoint. Revalidate memory permissions and source revisions before any resumed request. Show whether a resume will call a cloud provider and require the applicable consent.
- Reserve room for the next reviewer. If the task cannot fit, explain which inputs exceed the budget and require an explicit smaller scope; do not silently omit attachments or substitute summaries.
- Test large references, variable-length outputs, interrupted streams, stale source hashes, revoked memories, cancellation during resume, duplicate resume requests and process restarts. A fresh instance must reconstruct checkpoint state without rerunning completed calls.
- Retest the original failure shape with synthetic inputs of comparable size, then perform a separately labelled local-model run. Passing short mocked handoffs alone is not sufficient for this package.

### REL-001 implementation contract

- `review_partial_output` defaults to `false`. It requires at least two selected Bulters and attachment mode `reference`.
- An explicit token or application text limit marks that step `partial` with `error_code: output_limit` and preserves at most 16,000 characters.
- With opt-in and nonempty partial output, the next already-selected Bulter receives a flagged partial handoff. There is no retry, extra model selection or broader memory permission.
- A successful subsequent review leaves the run `completed_with_issues`. Office export remains blocked. JSON inspection remains available.
- A final-step output limit, empty partial text, network/provider error, cancellation or context overflow still prevents normal completion.
- New missions record `acceptance_status: not_assessed`; this slice does not add a user approval endpoint or machine acceptance engine.
- Provider output budgets now use the configured value for all supported adapters. Existing defaults remain unchanged.
- The UI checks backend capability before exposing the new option, and omits it from ordinary requests. An older running backend remains compatible while awaiting restart.
- Prompt guidance restricts agents to their own identity. This is advisory; REV-001 must make identity and review evidence structural.

### Definition of done for each pull request

REL-001 validation on 30 October 2026: 126 tests pass, including 22 new reliability cases; all three application JavaScript files pass syntax checks; 74 allowlisted files pass packaging preflight. An isolated browser smoke test with synthetic model streams confirmed that the author remains incomplete, the reviewer executes, the run visibly says “Review finished · incomplete draft,” and only JSON export is offered. After isolated checks, the normal loopback service was found stopped. The updated application was started with its existing local data, and the new option was verified in the live UI without starting a model mission. No real-provider recovery run or full presentation UAT is claimed. One existing Starlette/httpx deprecation warning remains.

- Reproduce the failure with synthetic, distributable fixtures before claiming the fix.
- Keep the diff focused and include migration/backward-compatibility behaviour where applicable.
- Run `python scripts/check_release.py` using the project's installed environment.
- Inspect UI behaviour for changed flows; unit tests do not establish usability or live-provider compatibility.
- Document what is implemented, what was tested and what remains unverified.
- Review exactly the intended staged files. Never stage runtime evidence, vaults, credentials, generated mission artifacts or personal screenshots.
- Merge only after review. Tag and publish a release from an inspected commit, not a dirty workspace.

### Repository handoff

Remediation branch: `codex/mission-reliability-remediation`. Existing uncommitted attachment-workflow changes preceded this work and remain intact. Reconcile those as a prerequisite review or separate commit before preparing the remediation PR; do not describe the combined diff as entirely new remediation work.

The repository's permitted edit scope currently covers `src/` and `scripts/`. A reusable local release command is included. A hosted GitHub Actions workflow is deferred until the repository-level workflow file is explicitly in scope. No remote push, repository creation or public release is part of this implementation slice.

## Warnings

- Partial review improves recovery, not factual correctness. Handoff reservation guards the application character limit, not provider token limits; missing draft content still requires further work.
- Existing Office template restrictions and lack of autonomous visual composition remain. The original end-to-end presentation scenario is still not ready to pass.
- Automated secret-pattern checks are a limited guard, not proof that all source or screenshots are safe to publish. Human review remains required.

### REL-002 progress: 1 November 2026

- Implemented preflight reservation for every later reviewer, including four-agent chains. Budgets are persisted with the mission and count JSON escaping rather than raw output length.
- A source that leaves less than 1,024 characters per prior draft after a 2,048-character optional-note reserve is rejected before inference. Sources are never trimmed. Notes remain selected dynamically within the actual context guard.
- Generation exceeding its reserved budget retains a marked incomplete prefix. Review proceeds only with existing explicit partial-review consent; no retry or additional paid request is introduced.
- Regression coverage uses 12,000-character synthetic evidence, oversized escaped drafts, two/three/four-agent teams, Unicode/control characters and preflight rejection without inference.
- Pending: immutable per-section revisions, explicit resume, restart/revocation/duplicate-resume tests and a representative real-provider run. REL-002 remains open. This change does not establish presentation acceptance.

### REL-002 recovery progress: 1 November 2026

- Added explicit recovery for failed, cancelled or interrupted reference missions created with source provenance. Completed agent steps are reused; the first unfinished step starts again. Partial text is not silently treated as a completed checkpoint.
- Each recovery creates a linked child mission. The original attempt and outputs remain intact. Each parent permits one child, with at most three recovery attempts per chain; no automatic retry occurs.
- Revalidate source hashes, agent configuration and every previously used note after vault sync. Changed or revoked inputs require a new mission. Cloud recovery requires renewed cloud/attachment consent. Recovery does not repeat Telegram notifications.
- The mission workspace offers **Resume unfinished steps**, explains new provider calls and shows recovery lineage. Legacy missions and Office edit modes do not expose recovery.
- Automated cases cover failed and crash-interrupted restart recovery, completed-step reuse, duplicate requests, cancellation, source absence, revoked notes, changed agents, missing cloud consent and the retry cap.
- Remaining: per-section work items and revisions, representative real-model validation and browser validation of the new control. Step-level recovery does not complete REL-002 or establish artifact acceptance.

### MEM-001 progress: 1 November 2026

- Missions can explicitly select up to 20 required notes. Selection uses only those notes in every step; no automatic retrieval substitutes other notes. An empty selection retains automatic retrieval.
- Required notes must be active and permitted for every team member and the whole mission's cloud policy. Missing, revoked or oversized selections fail before inference. Handoff budgets include the complete required-note payload.
- Step records expose note titles, categories, source paths and revision hashes. Required hashes are checked on recovery even when no prior step completed.
- Added reference/preference/demo categories to local memory and Obsidian note properties. Explicitly marked demos are excluded from automatic retrieval but may be selected deliberately. Existing unlabelled demo material needs user classification; titles alone do not establish preference authority.
- Validation: 150 tests pass, JavaScript syntax and 74-file packaging gates pass. An isolated browser check confirmed preference selection survives adding a reviewer and clearly labels demo notes. No customer data or live model calls were used. Review and end-to-end acceptance remain pending.

### ART-001B progress: 1 November 2026

- Unified Office relationship checks across paragraph preflight, placeholder export and exact-text export. External relationships are allowed only for recognized hyperlink types with bounded, structurally validated HTTPS targets and DNS-style hosts; targets are never fetched or resolved.
- Retain citation relationships byte-for-byte. Reject external templates, objects and images; scripts/file URLs; credentials; IP/intranet hosts; nondefault ports; malformed escapes/modes/XML; duplicate relationship IDs; DTDs; embeddings and ActiveX parts.
- Validation: 190 tests pass, all JavaScript syntax checks and the 74-file packaging gate pass. Synthetic DOCX/PPTX linked-run fixtures cover edit and placeholder exports, library reopening, and byte-for-byte equality of all unchanged package parts. API regression verifies rejection before model invocation.
- Remaining: independent code/security review and rendered template-fidelity acceptance. URL syntax checks do not prove source trustworthiness or DNS safety when a user later clicks a link. HTTP and non-HTTPS citation schemes remain unsupported. Issue #7 stays open and in review; broader presentation delivery is not ready for retest.

### REL-002 section checkpoints: 1 November 2026

- Added optional explicit section scopes (maximum six, 1,000 characters each). The selected team runs once per section, with a maximum 24 calls and the existing ten-minute attempt timeout. The composer discloses repeated provider calls and possible cloud charges before submission.
- Each section retains the complete original task, references and required notes. Prior agent outputs are handed off only within that section; they are not silently summarized or carried into unrelated sections. Preflight reserves budgets for every section before starting inference.
- Durable step records bind section ID/scope, draft attempt revision, source revision and provider outcome. Review state remains explicitly not assessed. Recovery reuses the completed prefix across section boundaries and restarts only unfinished work in a new child attempt.
- Section progress appears in the mission workspace. Office export is blocked until artifact assembly exists, so the last reviewer response cannot masquerade as the complete multi-section deliverable. JSON retains every section and draft.
- Validation: 198 tests pass, JavaScript syntax and 74-file package checks pass. New integration tests cover cross-section isolation, shared-source retention, process restart, exact-checkpoint recovery and unchanged original drafts; invalid/duplicate/oversized scopes and unsupported Office modes fail before inference.
- Pending: browser smoke test of the new section controls, representative local-model run, structured review and artifact assembly. No live provider call or rendered presentation acceptance is claimed. REL-002 remains open.

### REV-001 structured draft assessment: 1 November 2026

- Added optional user-defined structured criteria (up to eight) for two-Bulter reference missions, including section missions. The author receives criteria; the reviewer must return schema-valid JSON for every criterion and the exact retained draft hash.
- Reviewer and author identity come from execution records, never model headings. Records bind section, draft revision and SHA-256. Duplicate JSON keys, unknown fields, stale hashes, missing/duplicate criteria, empty pass evidence and invented quotations fail closed. Partial author text cannot receive a passing criterion assessment.
- Passing assessments require exact draft quotations; they do not verify external factual claims or source accuracy. Fail/unknown results remain needs_revision; invalid responses remain invalid. Both produce completed_with_issues while user acceptance stays not_assessed. Office export is blocked for this workflow until artifact assembly exists.
- UI exposes structured criteria and recorded findings. Context preflight reserves the review schema and criterion text. No extra retry or revision calls are introduced.
- Validation: 213 tests pass, JavaScript syntax and 74-file packaging checks pass. Tests cover forged identity, prose agreement, stale hashes, criterion coverage, duplicate keys, invented quotations, incomplete drafts and API status/export boundaries.
- Pending: deterministic slide timing and artifact-existence checks, artifact-hash binding, bounded revision rounds, browser smoke test and real-model evaluation. Issue #4 remains open and in progress; these are draft assessments, not presentation acceptance.

### REV-002 deterministic timing: 1 November 2026

- Added an optional whole-presentation time budget (1–240 minutes, including discussion), requiring structured review without section scopes. The author supplies bounded JSON slides with IDs, titles, body text, speaker notes and integer speaking seconds plus discussion seconds.
- The app validates the complete outline and calculates totals in integer seconds. Missing/ambiguous fields, duplicate slide IDs, coerced numbers and incomplete output cannot pass. Model-provided totals are not accepted. The check binds the exact draft hash.
- Reviewers receive the computed timing report. A model pass cannot override an overrun or invalid timing: the review remains needs_revision, execution completed_with_issues and user acceptance not_assessed. This validates declared timings, not actual delivery speed or a rendered artifact.
- Validation: 226 tests pass, JavaScript syntax and 74-file packaging checks pass. The original 27 + 5 minute failure reproduces as 1,920 seconds, 120 seconds over a 30-minute budget; exact-boundary, malformed timing and false-positive reviewer regressions pass.
- Pending: artifact creation/existence/hash verification, bounded revision rounds, browser checks and representative real-model evaluation. The JSON outline is not a finished presentation.

### Final acceptance sequencing

- Carter's intervention is deferred until the end. Complete remaining implementation and all feasible independent checks first; consolidate presentation, test evidence and limitations into one final review package.
- Code or security review still required by a work item is an independent validation task, not a reason to pause the rest of the backlog. Escalate early only for a genuine dependency on user input or new authorization.

### REV-002 bounded draft revision: 1 November 2026

- Added an explicit **Revise draft and review again** action for unresolved whole-draft structured reviews. It creates a linked child attempt, reruns both agents and supplies complete prior draft/review feedback as untrusted reference data. Prior attempts remain intact and new assessments bind the new draft hash.
- Reuses recovery's source, memory, agent and cloud-consent validation. Full feedback must fit preflight; oversized feedback is rejected without truncation or provider calls. Duplicate child attempts are blocked.
- At most two revision rounds are permitted, within the existing three-attempt recovery ceiling. A passing assessment stops revisions; disagreement remains visibly unresolved. User acceptance is never inferred. There is no automatic retry or paid loop.
- Validation: 231 tests pass, JavaScript syntax and 74-file packaging gates pass. New tests cover full author/reviewer reruns, new-draft hash binding, immutable history, duplicate requests, stop-on-pass, revision cap, missing cloud consent, changed sources and oversized feedback.
- Pending: browser validation, real-model evaluation, per-section revision, artifact assembly/verification and any separately consented automatic revision orchestration. Carter's final review remains deferred until independent work is complete.

### ART-001A artifact-bound Office peer review: 1 November 2026

- Office edit/design-reuse missions now accept two Bulters when explicit structured review criteria are supplied. Single-agent exact-text editing remains supported. This adds text replacement and resulting-file review, not layout editing or visual composition.
- The author proposes grounded replacements; the app applies them to a new Office package before invoking the reviewer. The reviewer receives the complete resulting paragraph projection and artifact SHA-256 instead of being asked to produce more replacement JSON.
- Persist the exact generated bytes privately, with source revision and mission identity. Structured assessment binds the text projection and actual artifact hash. Download checks stored bytes, hash, mission identity and passing review; it never regenerates a different revision from reviewer prose. Failed assessments block download.
- Reject resulting text that exceeds reserved review capacity rather than silently dropping paragraphs. Reference inputs remain untrusted; user acceptance stays not_assessed. The UI discloses package/text-only validation and pending rendered-layout inspection.
- Validation: 239 tests pass, JavaScript syntax and 74-file packaging checks pass. Synthetic DOCX/PPTX tests cover both edit modes, actual edited-text review, passing/failing verdicts, byte-exact export, mismatched format and stored-content corruption. Existing single-agent tests continue passing.
- Pending: rendered/layout validation, Office revision/recovery, browser and representative local-model checks, new diagrams/pictures and source-based composition. Issue #6 remains open and in progress; no presentation-readiness claim.

### ART-001A Office recovery and revision: 1 November 2026

- Extended explicit recovery and bounded revision to two-agent structured Office edit workflows. Recovery after an interrupted reviewer reuses exact artifact bytes under a new child ownership record and hands the artifact text, not author edit JSON, to the reviewer.
- Verify retained bytes, source/memory/agent permissions and the recomputed text projection before recovery or revision. Modified projections fail before inference. Revision creates a new artifact from the original source with full previous artifact/review feedback and a new hash-bound assessment; prior artifacts and missions remain unchanged.
- Corrected author checkpoint status when proposed edits cannot produce a valid artifact. The author step is failed, so recovery cannot skip nonexistent artifact creation.
- Validation: 247 tests pass, JavaScript syntax and 74-file package checks pass. DOCX/PPTX restart regressions cover reviewer interruption without repeated author inference, invalid author proposals, failed-review revisions, changed artifact hashes, exact export and corrupted projection rejection.
- Pending: browser/real-model checks, rendered-layout validation and visual composition. Single-agent legacy Office missions remain outside checkpoint recovery. Final user acceptance remains deferred.

### EVD-001 selected-source registry: 2 November 2026

- Added an opt-in citation requirement for timed structured outlines. The app records selected text attachments and connector snapshots by source ID, title, origin, available recorded date and content hash. It does not invent URLs or retrieval dates; absent dates stay explicitly unavailable.
- Each slide must include structured claims with retained-source IDs and exact evidence quotations. Unknown source IDs, invented quotations, missing slide claims, incomplete drafts and truncated connector evidence cannot pass source-reference checks. Failed checks block a model passing assessment from resolving the mission.
- Source-reference validity is distinct from factual accuracy, quotation context and claim entailment, which remain not_assessed. A supported quotation alone does not prove a claim. No automatic internet research or source authority verification is introduced.
- The registry and claims are included in context reservation, revision feedback and visible mission provenance. Existing attachment/cloud and connector-local-only policies remain in force.
- Validation: 256 tests pass, JavaScript syntax and 74-file packaging gates pass. Regressions cover invented source IDs/quotes, missing claims, partial/truncated references, empty-source preflight and a false-positive reviewer verdict.
- Pending: bounded online research and URL provenance, factual/entailment review, visual slide assembly and rendered validation. Issue #8 remains in progress; final acceptance stays deferred.

### ART-002 editable flow-slide composition: 2 November 2026

- Added opt-in standard PowerPoint composition inside the app, using the validated timed outline. It creates real editable text and flow-diagram shapes/arrows, speaker notes, timing footers and selected-source labels. At least one declared flow is required; describing a diagram in prose does not satisfy the mode.
- Resulting bytes use the same persisted artifact, hash-bound text review and integrity-checked download path as Office edits. Recovery/revision retains artifact lineage. User acceptance remains unassessed and each slide visibly identifies itself as a draft with validation pending.
- Layout budgets reject oversized titles/body/flow labels, unresolved markers and unknown/oversized citation lists rather than shrinking or deleting content. Full source quotations remain in speaker notes. No additional dependency, external call or standalone substitute presentation was introduced.
- Validation: 262 tests pass, JavaScript syntax and 75-file packaging checks pass. Integration tests inspect the actual PPTX: editable nodes/arrows, slide count, notes, timing, shape bounds, review hash and byte-exact download. Invalid-content regressions cover layout limits, placeholders and unknown source IDs.
- Remaining: template-aware styling, pictures with provenance, rendered clipping/readability validation, browser checks, real-model evaluation and bounded online research. Standard composition deliberately rejects uploaded templates; it is not template fidelity or a finished national-wallet presentation.

### ART-002 template theme composition: 2 November 2026

- Composition can now take an attached PPTX as an optional design reference. It retains the source theme, masters/layouts and slide dimensions, samples theme colors/fonts, and replaces obsolete sample slides with generated content on the composition grid.
- Preflight validates Office package safety and supported landscape dimensions before inference. Unsupported portrait/extreme dimensions or non-PPTX designs fail explicitly; no source file is modified.
- This is theme/master reuse, not reproduction of arbitrary slide-specific artwork or exact source arrangements. The UI states that limit. Source slide content is not silently copied into the new presentation.
- Validation: 265 tests pass, JavaScript syntax and 75-file package gates pass. Synthetic tests verify custom theme color/font adoption, unchanged theme/master bytes, retained dimensions, replacement of sample slides, full two-agent composition/export and portrait rejection before inference.
- Pending: real template render/fidelity checks, pictures and provenance, rendered readability/clipping validation, browser/real-model evaluation and bounded online research. Final user review remains deferred.


### ART-002 uploaded picture composition: 2 November 2026

- Composed decks can embed selected normalized image attachments in dedicated picture slides with captions and aspect-preserving placement. Editable flow diagrams remain required on separate slides. An optional requirement rejects missing uploads before inference and missing picture output before review.
- The app records attachment identity, filename and normalized-image SHA-256 in speaker notes and private artifact metadata. The exported file remains bound to the reviewed artifact hash. Existing local vision and attachment-sharing restrictions still apply.
- No remote image URL is fetched, no new dependency is added, and no rights or factual-interpretation approval is inferred from an uploaded image. Unknown image IDs, missing captions, mixed diagram/picture panels and non-normalized assets fail validation.
- Validation: 274 tests pass, all three JavaScript syntax checks and the 75-file source packaging gate pass. Synthetic integration tests inspect actual embedded bytes, captions, aspect ratio, provenance, exact downloads and required-picture failure before reviewer execution, with and without templates.
- Remaining: rendered readability/clipping and actual template fidelity, browser/real-model end-to-end evaluation, bounded online research and final user acceptance. Package/text review does not constitute visual acceptance.

### ART-002 explicit line overflow guard: 2 November 2026

- Fixed a layout hole: text within character limits could contain many short lines and overflow a slide panel. Composition now rejects explicit line counts exceeding panel height at the configured font and line spacing, including CRLF and PowerPoint soft breaks.
- Text panels and diagram nodes use explicit scaled margins, line spacing and zero paragraph spacing, avoiding inherited template paragraph gaps. CRLF/CR normalize to paragraph breaks without dropping content. Four short citation labels remain supported.
- Validation: 287 tests pass, all three JavaScript syntax checks and the 75-file package gate pass. Thirteen new regressions cover title/body/diagram/citation overflow for three newline forms and a valid four-reference panel with deterministic spacing.
- This guard detects explicit-line overflow only. Font-dependent wrapping, long words, overlapping template graphics and overall readability still require actual rendering and inspection; no visual acceptance is claimed. Issues remain open and final user review stays deferred.

### ART-002 reproducible local render evidence: 2 November 2026

- Added `scripts/render_presentation.py`: validates an exported PPTX against its expected artifact SHA-256 and Office package checks, runs local LibreOffice and Poppler, verifies the PDF page count and every slide image, then writes hashes for the PDF and per-slide PNGs into a report.
- Requires a new private output directory (mode 0700); existing evidence is never overwritten. Missing renderers, stale hashes, timeouts and incomplete output fail without a success report. Reports always leave visual inspection pending and user acceptance unassessed.
- Usage: `python scripts/render_presentation.py exported.pptx --sha256 ARTIFACT_SHA256 --output NEW_PRIVATE_DIRECTORY`. Local `soffice` and `pdftoppm` are optional system prerequisites for this developer validation tool; no Python dependency was added. It is not yet a browser render/review workflow.
- Validation: 294 tests pass, three JavaScript syntax checks and the 76-file source package gate pass. Seven regression cases cover success, stale hash, existing directory, missing renderer, wrong page count, missing image and timeout. A real local one-slide synthetic composition rendered successfully; its inspected image displayed the full title, body, three flow nodes/arrows and footer without visible clipping. Font substitution was apparent, so this is not font-fidelity acceptance.
- Remaining: multi-slide and real-template rendering, clipping/readability inspection of actual mission artifacts, browser/real-model end-to-end evaluation, online research and final user acceptance. Render evidence stays private and is not published with source.

## Warnings

- Rendering invokes installed native Office/PDF tools on validated files. Keep these tools updated and use trusted inputs. Successful rendering or page-count checks do not prove visual fidelity, factual correctness, licensing or acceptance.

### ART-002 raster integrity and text-presence checks: 2 November 2026

- Render evidence now fully verifies and decodes each PNG instead of accepting its file signature alone. Reports include raster dimensions and per-slide comparisons between editable PPTX text (including groups/tables, excluding notes) and extracted PDF text.
- Missing text is retained in the private report as `needs_review`; the CLI exits with code 2 while preserving the completed render. Whitespace and Unicode compatibility normalization tolerate ordinary wrapping. Empty-text slides remain unassessed, and neither text presence nor rendering grants visual/user acceptance.
- Validation: 300 tests pass, three JavaScript syntax checks and the 76-file source package gate pass. Added corrupt-raster rejection, missing-text/whitespace checks and grouped/table text coverage. A real two-slide synthetic diagram/picture deck rendered; both images were inspected with no visible clipping, and the picture/caption were present.
- The real test correctly surfaced an extraction discrepancy: a PDF CID marker interrupted the first title despite its visible text being complete. The warning remains in the private evidence. Text extraction can produce false alarms and can also include text that is clipped or obscured; it is a review aid, not a visual verdict. Font substitution, actual-template fidelity and end-to-end mission acceptance remain pending.

### ART-002 inspect unresolved artifact drafts: 2 November 2026

- Fixed a review-workflow gap: a completed author artifact was unavailable for visual inspection when its peer review had unresolved findings. A separate authenticated inspection-only download now serves the retained bytes for finished attempts, without changing review results or user acceptance.
- The endpoint requires a complete author step, matching mission ownership/format, matching artifact hashes and a freshly recomputed paragraph projection. Running attempts, partial authors, missing/corrupt artifacts and stale projections fail closed. Downloads are explicitly named review-only drafts with no-store and artifact-hash headers.
- The UI exposes a capability-gated inspection action. Ordinary completed-artifact export still requires the existing passing review and completed mission; the inspection action cannot bypass that export gate or mark acceptance complete.
- Validation: 316 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Sixteen DOCX/PPTX API regressions cover unresolved-review inspection plus hash, ownership, format, projection, partial-author, running and missing-artifact rejection. Each also confirms ordinary export remains blocked.
- Remaining: browser validation of the new action, actual mission/template rendering and end-to-end model evaluation. Draft inspection is for private review and is not a release or acceptance decision. Final user review stays deferred.

### REL-002 / REV-001 section-scoped revision rounds: 2 November 2026

- Section missions with complete structured author/reviewer pairs can now enter an explicit revision round. Each section receives only its own full prior draft and feedback; every section gets a fresh author/reviewer pair. The UI clearly labels this as revising all sections and gates it on server capability.
- All section context budgets and recorded section identities are checked before scheduling any model calls. An oversized later section rejects the whole request without creating a child attempt. Existing consent, source/memory revalidation, duplicate-child protection, two-round revision cap and three-attempt recovery ceiling remain in place.
- Original attempts remain immutable; new section reviews bind the new drafts. Passing reviews stop further revisions. This is not automatic orchestration, selective failed-section retry or Office artifact assembly; section Office exports remain blocked.
- Validation: 319 tests pass, three JavaScript syntax checks and the 76-file package gate pass. New end-to-end API cases verify section feedback isolation, all-section preflight, mismatched history rejection, immutable parent attempts, fresh review hashes and unchanged export/acceptance gates. Existing whole-draft revision and Office recovery tests still pass.
- Remaining: browser/representative-model validation, section artifact assembly, bounded online research, actual-template rendering and final acceptance. No user intervention is required for this slice.

### REL-002 / ART-002 restart-safe draft inspection: 2 November 2026

- Fixed a restart edge case in the inspection workflow: startup marks active missions interrupted, which previously hid a complete, retained author artifact even if only the reviewer was interrupted. The API and UI now permit inspection-only download for interrupted attempts with a complete author step.
- Ownership, format, artifact hash and projection checks remain mandatory. Running or partial authors remain blocked, as does ordinary accepted-output export. Inspection does not resume inference, change mission state or grant acceptance.
- Validation: 325 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Six fresh-app restart regressions cover DOCX/PPTX with completed, running and partial author steps. The active-run regression now sets its state after startup so it explicitly distinguishes a running mission from an interrupted one.
- Remaining: browser/real-model validation, section artifact assembly, bounded online research and actual-template/end-to-end validation. No acceptance criteria were closed by this change.

### REV-001 browser validation and attempt disclosure: 2 November 2026

- An isolated browser smoke test with synthetic data and mocked model responses found a misleading lineage message: revision attempts claimed completed steps were reused, although both agents ran again. Child attempts now record an explicit revision/recovery kind, and the UI describes the correct behavior. Older records without a kind use neutral wording instead of guessing.
- Browser validation confirmed unresolved composed-draft status, timing and structured-review displays, the inspection-only action, absence of ordinary completed-export controls, and visible revision history. After the fix, the browser correctly stated that author/reviewer run again and the original attempt is preserved. The inspection action was exercised; byte-integrity guarantees remain covered by API tests, not inferred from the unchanged browser view.
- Validation: 326 tests pass, three JavaScript syntax checks and the 76-file source package gate pass. Added executable JavaScript disclosure checks for revision, recovery, legacy and original attempts; strengthened API lineage assertions for revision and recovery. The synthetic server was stopped and its temporary browser tab closed.
- Remaining: representative real-model and actual-template tests, section assembly, online research and broader browser coverage. No private notes/customer template or paid inference was used; this synthetic smoke test is not final wallet-presentation acceptance.

### REV-001 / ART-002 real local-model prompt validation: 2 November 2026

- A bounded synthetic two-agent mission using the installed local gemma4:e4b model exposed two prompt ambiguities. The original author example omitted required flow_steps, and the reviewer later copied the timing-outline hash instead of the resulting artifact-review hash. Both failures were correctly rejected by existing validation.
- The timed author example is now mode-specific and includes real flow geometry for composition, with explicit instructions not to copy sample content/timings. Execution, initial context reservation and revision reservation use the same example. Timing/source hashes remain in stored provenance but are omitted from the model-facing deterministic-check summaries to avoid competing review hashes.
- Three isolated local runs were performed as the prompts were corrected: missing diagram rejected; artifact created but stale review hash rejected; then complete author/reviewer execution with criteria_pass and the requested 60 seconds plus zero discussion. Inspection and ordinary reviewed export returned matching artifact bytes. User acceptance remained not_assessed. No paid calls, private memory, customer template or substitute wallet presentation was used.
- Validation: 328 tests pass, three JavaScript syntax checks and the 76-file package gate pass. New tests validate both example schemas and strengthened composition tests ensure the outline hash is absent from reviewer prompts while timing results remain available.
- The actual local-model artifact was rendered and visually inspected: title, body, consent/issuance nodes and arrow were visible without clipping. PDF extraction still flagged title/body fragments despite their visible presence; the private render report retains needs_review. Font fidelity and extraction reliability remain unresolved.
- This single-slide synthetic success is not representative national-wallet acceptance. Remaining work includes broader model testing, actual-template fidelity, section assembly, bounded online research and final end-to-end acceptance.

### ART-002 supplied-template render validation and footer spacing: 2 November 2026

- Tested the user-supplied template privately through the app's upload, composition, local author/reviewer, inspection and reviewed-export paths using a one-slide synthetic brief. The initial run completed with a passing review and matching export hash. Rendering exposed an actual layout defect: generated timing text overlapped retained footer branding.
- The composition grid now reserves its bottom half-inch for retained footer material. Timing, citation, picture-caption and body panels were repositioned/sized together; five-node flows and four reference labels remain supported. This is a fixed reserved band, not arbitrary template collision detection.
- Validation: 329 tests pass, three JavaScript syntax checks and the 76-file package gate pass. A synthetic master-footer regression verifies preserved footer content and non-overlapping generated panels for both flow and picture slides.
- A second local app run created a fresh template-based artifact. Its rendered image confirmed the generated footer no longer overlapped the retained branding. That run's peer review was invalid and ordinary export remained unaccepted; inspection-only output was used for visual verification. This variability remains evidence against declaring end-to-end readiness.
- Private customer template, generated artifacts, databases and render images were not published. Font substitution/PDF extraction discrepancies, wider template layout fidelity, broader model reliability, section assembly and online research remain pending. No acceptance criteria were closed.

### REV-001 actionable invalid-review diagnostics: 2 November 2026

- The failed reviewer response from the recent local template test was malformed JSON, but the application previously displayed one generic error covering every validation failure. Review records now carry stable error codes and actionable messages distinguishing malformed/duplicate JSON, schema mismatch, wrong draft hash, criterion coverage, incomplete drafts and missing/unverifiable quotations.
- Existing UI and revision feedback already display/carry these records, so future failures identify the correction needed without another model call. Invalid results still contain no accepted criteria; no automatic JSON repair, hash substitution or weakened acceptance rule was introduced.
- Validation: 331 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Existing adversarial review tests now assert each diagnostic category; two new cases verify parser/schema errors do not echo payload content. Revalidation of the retained failed local response reports review_json while keeping the assessment invalid, without running inference or altering stored history.
- Remaining: reliable model conformance, wider model/browser tests, section assembly, online research and full template/end-to-end acceptance. Better diagnostics do not establish that a failed reviewer result is fixed or accepted.

### REV-001 schema-constrained local review: 2 November 2026

- Structured reviewer calls to local Ollama now supply a JSON schema using its documented format parameter, with zero temperature. The schema fixes the expected draft hash, criterion IDs and count while rejecting extra fields. Call options are copied; bot/mission configuration is not mutated. Other providers and ordinary drafting calls retain their existing request formats. Reference: [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs).
- Syntax constraints supplement rather than replace existing checks: exact evidence quotations, duplicate criteria, artifact identity, timing/source failures and user acceptance are still validated independently. Unsupported servers fail through the existing provider error path; no retry, cloud fallback or paid call is introduced.
- Validation: 333 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Regressions verify transport isolation, schema freshness and requested hash/count/IDs, unchanged stored team configuration, and continued rejection of invalid responses from a mock provider that ignores the schema.
- A bounded real local gemma4:e4b text mission completed both steps with criteria_pass and acceptance not_assessed. A separate template smoke test stopped before review because the author generated a zero-duration slide; it remained failed with no artifact. This run did not establish template-review reliability, and author schema conformance remains an explicit follow-up.
- Remaining: author conformance and wider local-model tests, provider-specific structured output beyond Ollama, section assembly, online research, template rendering/fidelity and final acceptance. No acceptance criteria were closed.

### REV-001 timed-author schema constraints: 2 November 2026

- Local Ollama timed-author calls now use the same TimedPresentation JSON schema as post-generation validation, including positive integer speaking durations, nonnegative discussion and bounded slide fields. The existing provider transport supplies zero temperature for these structured calls. Ordinary drafting and non-Ollama behavior remain unchanged.
- Validation: 337 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Composition integration tests assert the transmitted schema; four new cases prove zero, negative, boolean and string durations still fail before review/artifact export when a provider ignores grammar. Stored team configuration remains unchanged.
- A bounded real local-model run with the supplied template completed author/reviewer execution, passed the configured timing budget, and returned an inspection artifact matching its hash. However, it produced two slides totaling 90 seconds despite the brief asking for one slide and 60 seconds. The configured review criterion covered consent only, so the passing assessment did not detect that mismatch. This is explicitly not successful compliance with the full brief or final acceptance.
- Schemas constrain syntax and field bounds, not arbitrary natural-language requirements. Follow-up remains for explicit slide-count/exact-duration constraints and broader criteria coverage, alongside section assembly, research, actual-template fidelity and final end-to-end validation. No acceptance criteria were closed; all source/runtime artifacts stay private.

### REV-001 explicit slide-count and exact-duration constraints: 2 November 2026

- Added optional exact slide count and exact total duration inputs for timed presentations. Total explicitly includes discussion. Requests reject missing budgets, invalid types/ranges, targets above budget and impossible minimum per-slide timings before execution; no natural-language requirement is silently inferred.
- Constraints persist with the mission and carry into context reservation, author/reviewer prompts, local author schema slide-count bounds and revision attempts. Deterministic validation marks count/total mismatches invalid even when within the maximum budget; a model pass cannot override them or unlock ordinary export. The UI displays configured targets and observed counts/totals.
- Validation: 348 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Eleven regressions cover exact success, slide-count mismatch, under/over exact total including discussion, invalid input, false-positive peer review and preservation across revision.
- A bounded real local-model run using the supplied template and explicit one-slide/60-second constraints completed with one slide, 60 seconds, zero discussion and a passing review. Inspection returned bytes matching the artifact hash, while user acceptance remained not_assessed. This validates that synthetic scenario only, not arbitrary prompt compliance or national-wallet readiness.
- Remaining: browser validation of the new controls, wider model/template tests, section assembly, online research and final end-to-end acceptance. Requirements outside the configured checks still require appropriate review criteria and independent validation.

### REV-001 safe author-outline failure messages: 2 November 2026

- Fixed an error-reporting defect observed in the earlier local author failure: schema exceptions exposed raw input values and library internals in the mission error. Timed-outline parsing now uses one shared boundary that returns actionable format/type guidance without repeating model-controlled values or keys.
- Timing, source validation and artifact composition use the same parser. Invalid JSON, extra/duplicate fields and invalid durations remain rejected. Original model output stays in its existing private step record for inspection; no history is rewritten and no automatic repair or inference is performed.
- Validation: 352 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Four new cases cover private marker values/keys, malformed JSON and duplicate fields; existing API invalid-duration tests confirm the mission error is sanitized and artifact/export gates remain closed.
- Remaining: browser verification of exact constraints, wider model/template validation, section assembly, online research and final end-to-end acceptance. This diagnostic fix does not establish author correctness or complete any acceptance gate.


### REV-001 speaker-note review coverage: 2 November 2026

- Resulting PowerPoint artifact review now includes speaker-body notes, including composed timing/source notes. Previously reviewers only received slide text, so substantive speaker details were outside their evidence. Slide-number/footer placeholders remain excluded, and exact template-edit targets remain unchanged.
- New artifacts record projection version 2; inspection and recovery recompute that version while existing unversioned artifacts retain their original projection. Complete review text still must fit the reserved budget; notes are never silently truncated.
- Validation: 353 tests pass, all three JavaScript syntax checks and the 76-file package gate pass. Regression coverage verifies opt-in extraction, placeholder exclusion, peer evidence quoted from speaker notes, and exact inspection downloads with the new projection; existing legacy inspection/recovery tests also pass.
- Remaining: section assembly, bounded online research, broader browser/model/template validation and final end-to-end acceptance. This closes a text-review coverage gap, not rendered or factual acceptance; all issues remain open.


### REV-001 exact quotation preservation: 2 November 2026

- Found and reproduced silent trimming in the shared form-input configuration: source and reviewer quotations lost leading/trailing whitespace before exact-match validation. This could accept a submitted quotation that did not occur verbatim in the retained source or draft, and persisted peer evidence differed from the model response.
- Evidence strings now explicitly preserve whitespace while ordinary form fields retain their existing normalization. Source quotes still reject whitespace-only values; review quote bounds and safe error codes remain enforced. No dependency or network behavior changed.
- Validation: six regression cases failed before the fix. All 364 tests now pass, alongside three JavaScript syntax checks and the 76-file package gate. Eleven added cases cover spaces, tabs/newlines, Unicode whitespace, blank rejection, exact persisted peer evidence, and API missions where an inexact source or review quotation blocks a model pass and export.
- This is exact-text integrity, not factual truth or entailment. Existing mission history is not rewritten or retroactively revalidated. Section assembly, online research, broader browser/model/template checks and final end-to-end acceptance remain open.


### REL-002 grouped PowerPoint source completeness: 2 November 2026

- Reproduced omission of nested grouped diagram labels and table cells during PowerPoint source ingestion. The upload succeeded with only top-level text, so reviewers could receive an incomplete source snapshot and grouped text escaped the attachment reference-size check.
- Extraction now traverses nested groups iteratively in drawing order, retaining text and table cells once. Non-text connectors remain ignored. Existing decompression, extraction and attachment limits still apply; over-budget grouped sources are rejected rather than silently omitted. No new dependencies or network calls.
- Validation: all three new synthetic regressions failed before the fix. All 367 tests now pass, alongside three JavaScript syntax checks and the 76-file package gate. Tests cover nested label/table order, authenticated attachment snapshot retention and rejection when grouped text exceeds the reference limit.
- Existing retained snapshots are not rewritten; re-upload is needed to extract previously omitted group content. Drawing order is not a claim about visual reading order, and this does not add OCR, SmartArt/chart interpretation or rendered validation. Section assembly, online research and final end-to-end acceptance remain open.


### EVD-001 explicit excerpt provenance: 3 November 2026

- Saved research excerpts now accept an optional source title and HTTPS URL. The UI shows the URL as plain text and labels it user-provided, page not fetched. Recorded time means local save time, not an asserted retrieval/publication date. Existing text-only requests remain compatible.
- Provenance accompanies the selected evidence into the immutable mission source register and reference snapshot. Existing local-only restrictions, exact-quotation checks and source revision validation remain in place. URL validation reuses the bounded HTTPS citation syntax policy; no resolver, fetch, search or model tool was added.
- Validation: 375 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Eight new cases cover metadata retention into a mission, timezone-aware recording, no HTTP client creation, six unsafe URL forms rejected before storage and legacy requests. An isolated browser check saved synthetic provenance, displayed the unverified-source label and selected the excerpt for a local mission. The test server/tab were closed; no model mission or paid call ran in that browser.
- Remaining: automatic bounded online research and publisher/content verification, source URL inclusion in artifact citation rendering, section assembly, broader template/model validation and final end-to-end acceptance. A user-provided URL is not evidence that a page contains the excerpt. No acceptance gate was closed.


### EVD-001 citation provenance in composed artifacts: 3 November 2026

- Composed PPTX source labels now link to supplied HTTPS citation URLs. Cited-source titles, IDs, URLs, recorded timestamps and provenance labels are retained in speaker notes, making them available in the artifact-bound peer-review projection. Unused sources are not added to the slide notes.
- Composition revalidates URLs against the existing Office hyperlink policy before creating relationships. Missing URL/date/provenance remains explicitly not supplied/not recorded/unverified. Recorded time is labelled as distinct from retrieval/publication time. Full URLs stay in notes to avoid overflowing visible citation panels; multiline labels retain the correct link mapping. No URL is fetched.
- Validation: 380 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Five new cases verify native-library hyperlink reopening, provenance in notes and reviewer projection, exclusion of unused source metadata, three unsafe URL forms and multiline link mapping. Existing composition/template/inspection/recovery tests also pass.
- Remaining: publisher/content verification, automated bounded research, rendered hyperlink styling and representative template/model checks, section assembly and final end-to-end acceptance. A clickable citation and exact quotation do not establish factual support. No private source artifacts were published and no acceptance gate was closed.


### EVD-001 uploaded-source recording time: 3 November 2026

- New authenticated attachments now record a server-generated UTC save timestamp. Previously uploads had no date, leaving the mission source register and composed citation notes unable to identify when a source entered the app. The timestamp uses the existing recorded_at path and is not a publication or retrieval claim.
- No historical date is inferred or backfilled. Existing source snapshots remain unchanged, and their dates remain unknown. Document/image upload limits and binary privacy boundaries are unchanged.
- Validation: the DOCX/PPTX regression cases failed before the fix. All 383 tests pass, with three JavaScript syntax checks and the 76-file package gate. Three added cases cover timestamps bounded by upload execution, UTC awareness, preservation into mission registers and across app restart, and legacy sources remaining undated. No paid calls or private files were used.
- Remaining: bounded research, source verification, section assembly, representative model/template/render validation and final end-to-end acceptance. This source-recording fix does not close any acceptance gate.


### ART-001A unambiguous Office edit proposals: 3 November 2026

- Office edit parsing now rejects duplicate JSON keys and unexpected fields at both proposal and replacement levels. Previously duplicate keys used the final value silently, and extra fields were ignored, allowing an ambiguous proposal to become a changed Office file.
- Valid proposals still require exactly replacements containing old/new text, with unique exact paragraph targets and existing size limits. Invalid proposals return the existing sanitized correction message; no source text or payload fields are echoed. Two-agent author steps fail before artifact creation or peer review.
- Validation: ten duplicate/extra-field regression cases failed before the fix. All 395 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Twelve new cases cover DOCX/PPTX duplicate new/old/list keys, extra fields and API rejection with unchanged source bytes, no reviewer call, no artifact and blocked export. Existing valid edit/recovery tests pass.
- Remaining: section assembly, bounded research, representative model/template/render checks and final end-to-end acceptance. Prior mission history is unchanged; this parser fix does not close acceptance criteria.


### REL-002 single mission admission during preflight: 3 November 2026

- Reproduced a race where mission start checked for active work and then awaited vision/template preflight before reserving execution. A concurrent request could pass the same check and schedule another mission.
- A shared admission guard now covers start, resume and revision endpoints through preparation and task registration. Concurrent requests receive 409 immediately; they are not queued or retried automatically. Existing active-task checks still govern execution after preparation. Failed preflight releases the reservation.
- Validation: three concurrent request regressions failed before the fix. All 399 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Four added cases exercise suspended vision preflight versus a second start/resume/revision and successful admission after invalid preflight. Synthetic asynchronous HTTP requests run in one event loop with no real model calls.
- Scope is the documented single-process worker, not distributed scheduling or multi-worker hosting. Section assembly, bounded research, broader model/template/render checks and final end-to-end acceptance remain open. No acceptance gate closed.


### REL-002 preflight mutation boundaries: 3 November 2026

- Extended existing idle-mission checks to the admission/preflight interval. Credential saves/removals, document-to-memory approval and Obsidian sync now reject while preparation is awaiting a vision/template check. Bulter removal is also blocked during this short interval, before the queued mission record exists.
- Credential operations recheck both active execution and admission after acquiring their own lock, preserving the existing protection against changes between request parsing and Keychain access. Ordinary future bot edits retain their existing snapshot semantics. No credential backend, config or actual key was changed.
- Validation: all five new concurrency cases failed before the fix. All 404 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Tests suspend synthetic vision preflight, attempt each protected operation, verify 409, assert credential mocks were never invoked and retain the selected bot. Existing credential and ordinary mutation tests pass.
- This remains single-process coordination, not distributed locking or filesystem-level prevention of external vault changes. Section assembly, bounded research, representative model/template/render validation and final end-to-end acceptance remain open. No acceptance gate closed.


### ART-001 package identity ambiguity: 3 November 2026

- Office ingestion now rejects ZIP packages containing duplicate entry names. Previously a package with conflicting versions of the same document/slide XML was accepted, leaving interpretation dependent on a reader's duplicate-entry behavior. The shared ingestion check also protects editable-paragraph projection, exact edits and template exports before output construction.
- The error recommends resaving a clean Office file without echoing source text or internal filenames. No files are repaired, deleted or rewritten automatically. Existing size/macro checks remain in force.
- Validation: both DOCX/PPTX regressions failed before the fix. All 406 tests pass, three JavaScript syntax checks and the 76-file package gate pass. The two new cases exercise extraction, attachment parsing, review projection, edit/template output and authenticated upload rejection without persisting an attachment. Existing valid Office round trips pass.
- This check rejects duplicate names; it is not a complete Office format/security certification. Section assembly, bounded research, representative model/template/render checks and final end-to-end acceptance remain open. No private source files or paid calls were used.


### REV-001 shared slide identity validation: 3 November 2026

- Moved slide-ID uniqueness into the shared timed-presentation schema. Previously timing rejected duplicate IDs only after composition could create an inspectable artifact, while source validation could still report valid references for that ambiguous outline. Composition parsing, timing and source checks now use the same identity rule.
- Repeated IDs, including collisions after normal field whitespace trimming, fail before artifact creation or reviewer invocation in composition missions. The sanitized outline error now explicitly requests unique slide IDs. Ordinary export was already blocked by timing; this closes the earlier artifact-creation inconsistency.
- Validation: all three new cases failed before the fix. All 409 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Tests cover exact/whitespace-normalized duplicate identities across all shared parser consumers and an API mission with no artifact, no peer call, unchanged unassessed acceptance and blocked inspection/export. Existing valid composition and timing tests pass.
- Remaining: section assembly, bounded research, representative model/template/render checks and final end-to-end acceptance. Prior mission history remains unchanged; no acceptance criteria closed.


### ART-002 composition-aware local author schema: 3 November 2026

- Local Ollama composition requests now advertise the builder's title, overall body and flow-label ceilings (90, 700 and 50 characters) instead of the generic outline's 160/4,000-character limits and unbounded flow labels. Shared constants keep these schema ceilings aligned with construction checks. Explicit slide-count constraints still apply.
- Ordinary timed-outline schemas are unchanged, and per-request schema construction does not mutate stored bot configuration or the base schema. Runtime construction checks remain authoritative: diagram/picture panels still require body text at most 420 characters, with line/height and other semantic rules checked separately. No content is silently truncated or repaired.
- Validation: 411 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Two new cases verify default/exact-count schemas and isolation from ordinary outlines. Existing composition integration tests now assert the bounds actually sent to the author; all overflow/rejection tests pass. No real-model improvement rate or rendering acceptance is claimed.
- Remaining: bounded research, section assembly, representative model/template/render checks and final end-to-end acceptance. This reduces a schema/layout mismatch but does not complete any acceptance gate.


### REL-002 nested Word table evidence: 3 November 2026

- Word ingestion now reads nested table cells in document order instead of silently omitting their text. Nested evidence counts toward the existing extraction and attachment limits. Merged grid positions are visited once per underlying cell so they do not multiply nested content.
- Added an explicit 32-level table-nesting bound with a clear rejection message. No automatic flattening, truncation or source rewrite occurs. Existing snapshots stay unchanged; re-upload is needed for previously omitted content. This is textual extraction, not preservation of visual table geometry.
- Validation: three omission/budget/upload regressions failed before the fix. All 416 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Five added cases cover nested paragraph/table ordering, reference-limit rejection, authenticated snapshot retention, excessive nesting rejection and deduplication of merged cells. Existing ordinary document and Office round-trip tests pass.
- Remaining: bounded research, section assembly, representative model/template/render validation and final end-to-end acceptance. No private sources or paid calls were used; no acceptance criteria closed.


### ART-003 local-model retest and PDF extraction diagnostics: 3 November 2026

- Repeated the isolated local Ollama author/reviewer workflow using the supplied template and synthetic content. It completed with one slide, 60 speaking seconds, zero discussion, a passing configured consent-order criterion and inspection bytes matching the artifact hash. Acceptance remained not_assessed. This is one bounded scenario, not full natural-language compliance or national-wallet acceptance.
- Rendered that app-generated artifact privately. The title, body, two flow nodes/arrow and timing footer were visibly present without clipping, with the timing footer separated from template branding. PDF extraction nevertheless missed two fragments and contained 18 CID markers; the extraction warning remains unresolved. Template font fidelity is not established.
- Render reports now count possible unmapped CID/replacement-character markers and flag them separately from missing-text findings. The CLI suggests comparing rendered pages before diagnosing absent content. These are possible extraction anomalies, not definitive diagnoses: literal marker text is allowed, and missing-text/review/acceptance states are never cleared automatically.
- Validation: 419 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Three added cases cover CID markers, replacement characters, clean text and literal-marker matches. Applying the new diagnostic to the private PDF correctly reports 18 markers while retaining needs_review. Only source/tests and this sanitized summary are published.
- Remaining: bounded research, section assembly, representative model/template/render validation and final end-to-end acceptance. No paid model calls were made and no acceptance criteria closed.

### REL-002 / REV-002 combined section timing: 3 November 2026

- Structured section missions can now produce timed JSON outlines against one shared presentation budget. The app recomputes every execution-owned author draft, sums all slide and discussion seconds, and records section identities and draft hashes. Missing, duplicate, misattributed, partial or invalid sections leave the total unverified; cached per-step totals are not trusted.
- Individually passing peer reviews cannot override a combined overrun. The mission remains completed_with_issues, with a visible combined total and explicit revision action. Each section's revision receives aggregate arithmetic plus its own previous feedback, without another section's draft/hash. Recovery reuses completed checkpoints and recomputes the combined result; child attempts do not inherit stale aggregate verdicts.
- This is an outline prerequisite to section assembly. Exact whole-deck count/duration targets and PowerPoint composition remain rejected for sections; JSON inspection stays available. Passing declared arithmetic is not measured delivery time, factual correctness, an assembled artifact or user acceptance.
- Validation: 431 tests pass, three JavaScript syntax checks and the 76-file package gate pass. Twelve added cases cover aggregate arithmetic, scope/author completeness, stale cached verdicts, interrupted recovery, bounded revision and unsupported assembly/target combinations. An isolated browser check with synthetic model streams showed two passing 70-second sections as an unresolved 140/100-second total, with revision and JSON export available and no PowerPoint export. No paid or real-model calls were made for this slice.
- Remaining: section artifact assembly, bounded online research, representative model/template/render validation and the original end-to-end acceptance scenario. No acceptance criteria were closed.

### REV-002 exact targets across section outlines: 3 November 2026

- Exact slide-count and duration controls now apply to the combined section outline. A shared validator checks the final totals; each section retains its own draft hash and timing check without incorrectly inheriting the whole-presentation exact target. Prompts identify the targets as shared across the configured number of sections, and local author schemas allow section-sized output.
- Impossible targets (fewer slides or seconds than nonempty sections) reject before inference. Aggregate mismatches keep the mission unresolved even when section peer reviews pass. Existing explicit recovery/revision recomputes the totals and carries aggregate correction feedback. PowerPoint section assembly remains unsupported and blocked.
- Validation: 437 tests pass, all three JavaScript syntax checks and the 76-file packaging gate pass. Added exact count/duration mismatch combinations, impossible-target rejection and exact-target recovery/revision coverage; replaced the two prior tests that rejected now-supported section targets. Existing whole-outline exact checks still pass.
- An isolated synthetic browser check showed two passing section reviews with combined exact targets of 2/3 slides and 140/100 seconds. The mission remained unresolved with revision and JSON inspection available; acceptance stayed unassessed. No real-model or paid calls were made in this slice.
- Remaining: section artifact assembly, bounded online research, representative model/template/render validation and original end-to-end acceptance. Passing declared totals does not establish actual presentation delivery time or user acceptance. No acceptance criteria closed.

### REL-002 / ART-002 combined outline handoff: 3 November 2026

- Added an authenticated combined-outline JSON download for complete timed section missions. It recomputes timing and peer reviews from retained outputs, verifies execution-assigned section/agent identities, rechecks required source quotations, and enforces the 60-slide whole-outline bound. Cached passes cannot bypass these checks.
- The combined manifest preserves slide content and notes, sums discussion time, and uses unique generated slide IDs with explicit mappings to each original section/slide and draft hash. Original mission checkpoints remain unchanged. Downloads are deterministic, no-store, hash-labelled, and explicitly mark artifact review and user acceptance unassessed. No PowerPoint export is enabled by this slice.
- A bounded local gemma4:e4b run completed two synthetic sections and two hash-bound reviews, with exactly two slides and 120 seconds total. The new endpoint successfully combined that actual app output. An isolated browser check showed the combined-outline download, passing totals and unassessed acceptance. This small scenario is not representative national-wallet acceptance; no paid calls, private notes or customer template were used.
- Validation: 446 tests pass, three JavaScript syntax checks and the 76-file packaging gate pass. Nine added assembly cases cover retained provenance, repeated section-local slide IDs, stale review hashes, wrong identities, swapped scopes, incomplete drafts, timing, size bounds and valid/invalid citations. Existing recovery/revision integration cases now verify deterministic download bytes, SHA-256 headers, unresolved-parent rejection and continued Office-export blocking.
- Remaining: PowerPoint section assembly and artifact-bound review, bounded online research, representative template/render validation and the original end-to-end acceptance exercise. No acceptance criteria closed.

### ART-002 section PowerPoint inspection: 3 November 2026

- Complete timed section missions can now download an inspection-only PowerPoint built by the app from their revalidated combined outline. The existing layout builder preserves section order, text, notes and declared timings, and can compose explicit flow nodes/arrows and selected pictures. Picture bytes must match the original mission attachment revision; missing, changed or unselected pictures reject. Layout-limit failures do not silently omit content.
- This uses the standard layout, with no section template reuse yet. The response identifies inspection-only status and its SHA-256, disables caching, and creates no accepted artifact record. Existing section peer assessments are not promoted to reviews of the new file; ordinary Office export remains blocked. The UI labels the download as not reviewed.
- Validation: 452 tests pass, three JavaScript syntax checks and the 76-file packaging gate pass. Six added cases verify two-slide ordering, editable flow text, speaker notes, actual picture embedding, unchanged mission/artifact state, hash headers, stale review rejection, oversized text rejection and missing/changed picture rejection.
- Downloaded and rendered the deck from the earlier real local-model two-section synthetic mission through the new app endpoint. Both rendered pages visibly contain the correct title/body and 60-second footer without obvious clipping. PDF extraction still flags missing-text/possible unmapped glyphs (renderer exit 2); those findings remain open. This text-only render does not validate picture/diagram rendering or font fidelity for this workflow.
- Remaining: artifact-bound review of assembled sections, section template reuse, bounded online research, representative rendering and original end-to-end acceptance. No paid calls or customer materials were used in this slice; no acceptance criteria closed.

### ART-002 provenance in section inspection decks: 3 November 2026

- Closed a traceability gap: combined-outline JSON contained section/draft mappings, but the downloaded section PowerPoint did not. Each slide's speaker notes now retain application-generated mission/section/original-slide identity, assembled slide ID, exact author-draft SHA-256 and reviewer identity. Artifact review and user acceptance are explicitly unassessed. Original speaker notes remain intact and mission checkpoints are not rewritten.
- Validation: all 452 tests, three JavaScript syntax checks and the 76-file packaging gate pass. Expanded the successful text/flow and picture assembly regressions to parse the actual PPTX note metadata, check every value against the source checkpoint, preserve original notes and reject cross-section hash leakage. Test count is unchanged because these assertions extend existing cases.
- Independently downloaded the earlier synthetic local-model mission through the updated app endpoint and verified both slide provenance records against their original draft hashes; the mission stayed unchanged. No new model calls or customer materials were used. No rendered layout change is claimed; existing PDF extraction findings remain open.
- Remaining: artifact-bound section review, template reuse, bounded online research, representative rendering and final end-to-end acceptance. The note metadata is traceability information, not a digital signature or proof of acceptance. No acceptance criteria closed.

### ART-002 selected templates for section inspection: 3 November 2026

- Timed structured section missions can now select a PPTX design template. Existing package/layout preflight runs before model calls; DOCX and incompatible designs reject. The inspection download requires the template to remain selected and match its original mission revision before using its bytes.
- Reuse is limited to the existing composition builder's theme, masters/layouts and dimensions. Sample slides are replaced; arbitrary sample-slide artwork is not reproduced. The resulting file remains inspection-only with no artifact-bound review or acceptance promotion. Untimed section templates and section composition/review mode remain rejected.
- Validation: 460 tests pass, three JavaScript syntax checks and the 76-file packaging gate pass. Eight additional cases cover valid/missing/changed templates, retained dimensions and removed sample content, section start/recovery/revision with templates, and DOCX rejection before inference with no mission created. Existing whole-presentation template and section provenance checks pass.
- No new real-model calls or customer materials were used. Rendered fidelity for this section-template path remains unverified; no original national-wallet acceptance is claimed. Remaining: artifact-bound section review, bounded online research, representative template/render validation and final end-to-end acceptance. No acceptance criteria closed.

### ART-002 stable section inspection bytes: 3 November 2026

- Section inspection downloads previously rebuilt the PPTX ZIP on every request, so file hashes could change independently of section content. The app now retains the first composed file in a separate private section_draft record, bound to the complete mission revision, SHA-256 and extracted slide/speaker-note projection. A single-worker lock prevents concurrent first downloads from building competing files.
- Every download still revalidates section timing/reviews, sources and selected assets. Retained bytes, ownership, source revision and text projection must match; changed evidence rejects without silently replacing the retained file. Restart/repeated downloads return identical bytes. Mission acceptance and ordinary artifact records remain unchanged; this is a prerequisite for later artifact-bound review, not that review itself.
- Validation: 467 tests pass, three JavaScript syntax checks and the 76-file packaging gate pass. Seven added restart/integrity cases cover retained bytes, hash, projection, ownership, mission revision and changed mission data. Existing text/flow, picture and template cases assert repeated downloads do not invoke composition again and preserve exact bytes.
- Independently downloaded the earlier synthetic local-model section result through two fresh app instances: identical files returned, with no mission mutation. No new model calls or customer materials used. No new rendered validation claimed; existing rendering findings remain open.
- Remaining: artifact-bound section review, bounded online research, representative template/render validation and final end-to-end acceptance. No acceptance criteria closed.

### EVD-001 explicit public web retrieval: 3 November 2026

- Added an app connector and UI control to retrieve one explicitly submitted public HTTPS page. It validates every DNS answer, rejects private/link-local/multicast destinations, pins the checked address while verifying TLS against the original hostname, and sends no cookies or credentials. Queries/fragments/custom ports and redirects are rejected. No scripts, linked pages or model-selected URLs are executed/fetched.
- Static HTML/plain text is bounded to 256 KiB, with socket timeouts and a response deadline. DNS resolution remains subject to the operating system. Unsupported/compressed responses and invalid decoding reject with fixed messages. Only 6,000 characters are retained; longer results remain visibly truncated and cannot pass complete-source citation checks. No new dependencies.
- Retrieved records remain local-only and explicitly selected for missions. They retain actual retrieval time, URL and extraction scope; source registers and slide notes preserve the retrieval date separately from save/publication dates. Pasted excerpts remain labelled as not fetched. An isolated browser check exposed and fixed an initially hardcoded unfetched label for the new records.
- Validation: 492 tests pass, all three JavaScript syntax checks and the expanded 78-file package gate pass. Twenty-five new cases cover URL/DNS restrictions, mixed public/private answers, address pinning/TLS hostname, redirects/type/compression/size/encoding rejection, time limits, local evidence/truncation/provenance and browser label logic.
- Live bounded fetch and browser workflow succeeded against example.org (577 bytes, 171 extracted characters). The Singpass homepage did not return HTTP 200 and was rejected without following it or saving fabricated evidence. This does not prove usable wallet-country research yet. No private data or paid model calls used.
- Remaining: source discovery, safe handling of redirected/long source pages and usable research excerpts, artifact-bound section review, representative template/render validation and the original end-to-end acceptance exercise. Public retrieval is now available; autonomous research and factual claim verification are not established. No acceptance criteria closed.

### EVD-001 verified excerpts from long public pages: 4 November 2026

- Public retrieval now accepts an optional exact excerpt up to 6,000 characters. The app fetches the bounded page and verifies that passage against extracted static text before saving anything. This makes relevant passages beyond the initial preview limit usable without treating a truncated whole-page preview as a complete source.
- Records retain only the selected passage plus its character offsets, full extracted-text length/hash, actual retrieval time and URL. Scope explicitly says selected excerpt, not whole page; it is carried into mission source registers and slide notes. Claims can quote the retained excerpt but cannot cite omitted surrounding text. Existing whole-page truncation and local-only restrictions remain unchanged.
- Validation: 497 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Five added cases cover exact passages beyond 6,000 characters, absent/oversized/wrong-type excerpts, repeated passages, source hashes/offsets, scoped slide-note provenance and rejection of quotations outside the retained passage. Invalid excerpts save no evidence; invalid form types/lengths reject before retrieval.
- An isolated browser flow fetched and verified the public example.org heading as an excerpt, then displayed actual retrieval provenance and the explicit excerpt-only scope in the reference inbox. No model calls, private sources or paid services used.
- Remaining: source discovery and redirected pages, artifact-bound section review, representative wallet-country research/template/render validation and final end-to-end acceptance. Excerpt matching does not prove claim truth or completeness of the surrounding context. No acceptance criteria closed.

### EVD-001 bounded same-origin redirects: 4 November 2026

- Public retrieval now follows at most three same-origin HTTPS redirects, checking and pinning public DNS addresses again for every request. Cross-origin changes, HTTPS downgrades, credentials, queries/fragments, unsupported ports, loops and excess hops reject before contacting an unsupported destination. Each request retains existing byte/time bounds; DNS remains subject to OS resolution.
- Saved evidence preserves the requested URL, final source URL and redirect chain. Mission source registers retain that provenance and the reference inbox displays the redirect count. No cookies, scripts, linked pages or model-selected requests are enabled.
- Validation: 513 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Sixteen added cases cover all five supported redirect statuses, unsafe targets, loops, hop limits and DNS rebinding. A live app retrieval of the Singpass homepage succeeded through one same-origin redirect to /main/ (141,263 bytes; 3,852 static-text characters). The IN Groupe www homepage's cross-origin redirect remained rejected.
- Browser validation of this change is pending: automatic approval review rejected opening the isolated local test app because the approval service reported a usage limit. No alternate browser or control surface was used to bypass that rejection. Automated checks and live retrieval do not substitute for this UI check.
- Remaining: artifact-bound section review, source discovery and representative wallet-country research, template/render fidelity and final end-to-end acceptance. No paid calls or private materials used; no acceptance criteria closed.

### ART-002 source changes during section composition: 4 November 2026

- Found a race in inspection downloads: template/picture revisions were checked before awaiting threaded composition, allowing an edited or removed source to become stale before the draft was retained and returned. The endpoint now rechecks the mission and used asset revisions after acquiring its lock and again after composition, before saving any bytes. Changed inputs return 409 without creating a retained draft or overwriting the changed source.
- Validation: 516 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Three added integration cases change the mission, picture or template from inside the composition worker and verify rejection with no retained draft, artifact creation or acceptance promotion. Existing repeated-download and restart cases still pass.
- No model calls or private materials used. Browser validation remains pending under the previously reported approval-service limit; no workaround was attempted. Artifact-bound section review, representative research/rendering and final end-to-end acceptance remain open. No acceptance criteria closed.

### ART-002 independent PDF extraction diagnostics: 4 November 2026

- The renderer now cross-checks flagged PDF text with local Poppler pdftotext when available. Reports retain per-page primary findings, secondary findings and which fragments are missing in both versus found by the second extractor. Missing tooling, timeouts, decoding/process errors and page-count mismatches produce explicit unavailable diagnostics without replacing the original report. No new Python dependencies; pdftotext is optional.
- A fresh render of the earlier two-slide synthetic local-model section artifact reproduced one primary extraction miss per slide. Poppler found both fragments, with zero missing expected fragments on either page. This establishes extractor disagreement for that artifact, not clipped content or complete visual fidelity. Primary needs-review status, CLI exit 2 and pending visual/user acceptance remain intact.
- Validation: 524 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Eight added cases cover secondary success/failure, empty-page identity and retention of needs-review status despite a successful independent extraction. No new model calls, customer material or UI bypass used.
- Remaining: artifact-bound section review, representative research/template/font/render validation and final end-to-end acceptance. Browser checks remain pending under the previously reported approval-service limit. No acceptance criteria closed.

### ART-002 section authoring matches inspection layout: 4 November 2026

- Timed section authors previously received ordinary outline guidance and broad schema limits despite their output feeding the inspection compositor. They now receive the same title/body/flow-label schema ceilings as whole-deck composition, a structured diagram example and explicit picture/flow layout guidance. Selected image IDs, captions, panel text limits and inspection-only status are explained; ordinary untimed/reference outlines are unchanged.
- Guidance lives in the shared timing prompt, so initial/revision preflight counts it and recovery receives it consistently. Exact slide totals remain shared across sections rather than imposed on each section. These generation constraints reduce avoidable export failures but do not prove font-dependent wrapping or visual fidelity.
- Validation: 528 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Four new scope cases plus expanded eight section start/recovery/revision/template combinations verify prompts and actual local response schemas. A fresh bounded local gemma4:e4b run completed two synthetic slides and two hash-bound peer reviews at 120 seconds total; app inspection download succeeded with matching SHA-256 and both expected titles. User acceptance remained unassessed. The first sandboxed attempt could not reach the local provider; the authorized network-enabled retry succeeded.
- No paid calls, customer templates or personal notes used. This text-only synthetic check does not validate generated diagrams/pictures or the original wallet-country brief. Artifact-bound section review, representative research/rendering and final end-to-end acceptance remain open; browser validation remains pending under the reported approval-service limit.

### ART-002 section layout failures enter revision workflow: 4 November 2026

- Timed section drafts now undergo the real inspection compositor's package/layout checks before peer review. Previously an outline could receive a passing model review and completed status, then fail only when inspection was downloaded. The new check detects incompatible text/line budgets, flow labels, image selection, citations and selected asset revisions without retaining or accepting a temporary artifact.
- Invalid layout remains visible on the author step, is supplied to the reviewer, blocks promotion of a passing peer result and leaves the mission completed-with-issues. Explicit revision receives the original draft and deterministic layout finding; successful replacement drafts are checked again. Initial and revision budgets reserve space for these findings. The UI displays layout status while keeping visual appearance unassessed.
- Validation: 533 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Five added end-to-end API regressions cover oversized titles, panel body overflow, oversized flow labels, unknown image IDs and excessive explicit line breaks. Each verifies that a model pass cannot bypass the layout failure, no artifact is retained, explicit revision repairs the draft, inspection succeeds and parent history/acceptance remain unchanged.
- No model calls, private material or browser bypass used in this slice. Browser checks remain pending under the reported approval-service limit. Successful composition is not rendered visual validation or artifact-bound review; those and representative wallet-country acceptance remain open.

### REV-001 exact section artifact review evidence: 4 November 2026

- Added an authenticated section review-text download and UI control. It reuses inspection's complete source/review/timing/byte-integrity checks, then extracts slide text and speaker notes from those exact retained PPTX bytes. The JSON carries the artifact SHA-256, versioned review projection and a separate hash of the exact review text, using the existing whole-artifact review representation.
- This provides a reproducible input for subsequent artifact-bound review instead of reviewing the earlier author outline. Downloads are deterministic and no-store. The evidence explicitly leaves artifact review, rendered appearance and user acceptance unassessed; it does not invoke reviewers, enable ordinary Office export or mutate mission acceptance.
- Validation: 540 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Seven additional restart/tampering combinations cover the review endpoint; expanded text/flow, picture and template cases verify its projection and hashes against actual PPTX notes/text. Independent extraction of the earlier synthetic local-model deck matched exactly, repeated downloads were identical and mission state remained unchanged.
- No new model calls, private material publication or browser bypass. Browser UI validation remains pending under the reported approval-service limit. Scheduling reviewers against this retained projection, representative research/rendering and final end-to-end acceptance remain open.

### REV-001 two local reviews of assembled section artifacts: 4 November 2026

- Added an explicit app action to run both original local Bulters as independent reviewers of the exact retained section artifact projection. Each assessment is bound to its execution-assigned reviewer identity, review-text hash and PPTX SHA-256. Neither sees the other's verdict. The app validates criteria/quotations and retains a separate review mission; parent checkpoints and user acceptance remain unchanged.
- Admission rechecks bot/source/note revisions, rejects cloud teams, preflights both complete contexts without truncation and serializes with other mission work. Selected notes are checked again before each review. Runs support cancellation, restart interruption, output limits and a ten-minute timeout; at most three explicit review attempts are permitted per source mission. No automatic retry or paid-provider call is enabled.
- Validation: 551 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Eleven added cases cover dual passing/stale-hash reviews, provider/output-limit failure, cancellation, cloud rejection, changed bots/sources, revoked memory, oversized context and attempt limits. A bounded real local gemma4:e4b check reviewed the earlier synthetic two-slide app artifact twice; both hash-bound assessments passed, parent state was unchanged and ordinary Office export remained blocked.
- Remaining: carrying artifact-review findings into section revision and integrity-checked final download, representative wallet-country research/rendering, browser validation under the previously reported approval-service limit and final user acceptance. Text review is not visual or factual acceptance. No customer materials or paid models used.

### REV-001 exact download after dual section text review: 4 November 2026

- Completed section artifact review missions can now download the exact retained PPTX through the standard export route and an explicitly labelled UI control. Export rechecks source assembly/integrity, parent ownership/team/criteria, both distinct reviewer identities and completion, the raw criterion/quotation assessments, review-text hash and artifact SHA-256. Cached passing labels alone cannot authorize download.
- Only the reviewed PPTX bytes are returned: DOCX conversion and template substitution reject. Downloads are no-store and explicitly identify two passed text reviews with visual/user acceptance unassessed. Parent and review records are not rewritten and no artifact is regenerated to satisfy a stale review.
- Validation: 559 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Eight added tampering cases cover artifact/projection hashes, reviewer identity, incomplete/missing reviews, changed criteria, malformed raw review and changed retained bytes. Existing cases now verify successful exact-byte export plus rejected conversion/template substitution. Independently reopening the earlier real-local-model dual review returned identical reviewed bytes and left acceptance unchanged; no new model calls used.
- Remaining: carrying artifact findings into explicit section revision, representative wallet-country research/template/render validation, browser checks under the reported approval-service limit and final user acceptance. Download availability is not proof of visual or factual acceptance. No private material published.

### REV-001 artifact findings feed explicit section revision: 5 November 2026

- Added an app action to revise sections from completed, actionable artifact assessments. It verifies original team/criteria, both reviewer identities/completion, the retained artifact/projection hashes and raw assessment validity before using findings. Invalid or stale reviews require another review; fabricated issue status without actual findings cannot trigger revision.
- Verified whole-artifact findings are clearly labelled reference data and passed into the existing per-section revision workflow. Standard source/memory permission checks, complete-context preflight, duplicate-child guards and revision limits still apply. Parent drafts and artifact assessments stay immutable; regenerated sections require fresh section and artifact reviews before their new bytes can be exported.
- Validation: 566 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Seven added API workflow cases cover a complete failed-artifact-review → section revision → fresh dual artifact review → exact export cycle, plus stale hash, wrong identity, incomplete review, changed criteria, invalid raw assessment and absence of actual findings. Duplicate revision requests and reuse of the old review for new bytes remain blocked.
- No new model calls or private materials used. Browser validation remains pending under the previously reported approval-service limit. Representative wallet-country research, real-template/diagram/picture rendering and final end-to-end user acceptance remain open; this synthetic workflow does not establish those outcomes.

### ART-002 combined template, diagram and picture validation: 5 November 2026

- Added regression coverage for using a selected PPTX template and selected picture together in one section mission, including rejection when either asset changes. The valid case checks both section order and editable flow text, template dimensions/sample removal, picture embedding, retained review projection, deterministic downloads and unassessed acceptance. Earlier fixtures exercised these assets separately.
- Independently submitted the supplied private template and a synthetic wallet illustration to an isolated app, then downloaded the app-composed two-section inspection deck. Rendered both pages and inspected them locally: five flow nodes and four arrows are visible, the picture retains its aspect ratio, caption/body/title are readable, and application content is separated from the retained footer band. This is a synthetic layout check, not a substitute for the requested country-research presentation.
- Font fidelity remains unresolved with stronger evidence: generated text requests Aptos, while the rendered PDF reports LinuxLibertineG. The primary extractor flagged four/three fragments; independent Poppler extraction found all expected fragments on both pages. No font-fidelity or full template-artwork reproduction claim is made. Template, screenshots, render files and runtime data remain private.
- Validation: 569 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Three added mixed-asset cases pass. No model calls or paid services used. Remaining: font-correct rendering, representative research/end-to-end validation, browser checks under the existing approval-service limit and final user acceptance.

### ART-002 isolated font lookup for local rendering: 5 November 2026

- Added paired optional `--font-config` and `--font-dir` renderer arguments. These select an existing trusted Fontconfig configuration and existing licensed font directory for the renderer subprocess only. Private output-local XDG font lookup/cache paths avoid system font installation, font copying or changes to existing configuration. The selected configuration must support XDG font directories. Reports record whether custom lookup was used and the font names observed in the PDF.
- Diagnosed the prior substitution using controlled renders: adding a font directory alone did not resolve it, while explicitly selecting the bundled existing Fontconfig configuration plus the locally installed Office fonts did. The app-generated mixed template/flow/picture artifact now renders with Aptos reported on both pages, and primary extraction finds every expected fragment. Both corrected pages were inspected locally: title/body, five flow nodes/arrows, picture/caption and application footer remain readable without observed clipping. Source PPTX bytes were unchanged.
- Validation: 575 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Six added cases cover subprocess-only font lookup, preservation of existing configuration and parent environment, missing/unpaired/wrong-type inputs and rejection before output creation. No new dependencies, model calls, paid services or redistributed fonts.
- This resolves the observed font substitution for the tested local renderer setup; it is not a guarantee for arbitrary fonts/templates. Private render evidence remains local. Representative country research/end-to-end validation, browser checks under the existing approval-service limit and final user acceptance remain open.

### EVD-001 composition designs separated from research: 5 November 2026

- Fixed a research-preflight conflict: selected composition templates were treated as ordinary factual references, consuming text budgets and potentially blocking required citations when sample text was truncated. For whole-deck composition and timed sections, the selected design now supplies geometry/theme only. Its mission snapshot explicitly marks design-only scope and excludes sample text from generation and citation evidence. Original attachment bytes and revision hashes remain intact for composition/integrity checks.
- The UI explains this boundary. Ordinary reference and exact-edit workflows retain their existing content behavior; a design alone cannot satisfy the requirement for research sources. Separate selected research references still enforce complete-source and quotation checks.
- Validation: 579 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Four new cases cover section/whole-deck composition with a long truncated design plus valid research, rejection of design-only citation missions and unchanged ordinary-reference limits. Both supported composition paths complete and export/inspect with original design records unchanged.
- Independent app retrieval succeeded for the public IN Wallet product page, Singpass app page and Estonian RIA wallet procurement announcement. The two long pages remained correctly truncated; explicitly selected exact excerpts were re-fetched and verified at 149/182 characters without truncation. Singpass retained 4,363 characters. These are retrieval checks, not evidence that IN Groupe operates wallets in those countries, nor complete comparison research. No model calls or private material publication used.
- Remaining: representative researched presentation generation/review/rendering, browser validation under the existing approval-service limit and final user acceptance. Source discovery in this check was operator-directed; autonomous research is not established.

### EVD-001 required citations in local author schemas: 5 November 2026

- A larger local-model functional test used three retained official sources, the supplied design and a synthetic picture, requesting three sections/six slides/30 minutes. It correctly remained unresolved: authors omitted all claim citations, repeated the six-slide whole-deck target per section, and some peer evidence/layout checks failed. No accepted presentation or completed export was claimed.
- Fixed the citation-generation gap: when citations are required, Ollama author schemas now require a nonempty claims field on every slide and restrict citation IDs to the actual selected source register. Previously the prompt required citations while the schema allowed them to be omitted. Existing exact-quotation and semantic validation remain mandatory; schema compliance alone does not prove factual support. Optional-citation workflows retain their prior schema.
- Validation: 583 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Four new schema cases plus expanded real-request assertions cover required fields, selected IDs, empty-register rejection and isolation from optional schemas. A bounded two-call local-model retest with one researched section/two slides completed with valid source quotations, passing layout/timing/peer checks and an app inspection download. Acceptance remains unassessed; this smaller retest does not clear the failed three-section scenario.
- Remaining functional findings include per-section allocation of exact slide targets and broader researched multi-section review/rendering. Browser checks remain pending under the reported approval-service limit; final user acceptance and autonomous source discovery are not established. No paid services or personal notes used; private template/runtime artifacts remain unpublished.

### REL-002 explicit per-section slide allocation: 5 November 2026

- Added optional ordered slide counts per section, exposed beside section scopes. Allocations require timed sections, one positive integer per section and an exact whole-deck slide count equal to their sum. No even split is inferred for existing missions.
- Initial and revision preflight, generation prompts, local author schemas and post-generation checks use each explicit section target. Combined validation recomputes the distribution from original drafts, so a correct global total cannot hide slides assigned to the wrong sections. Resume/revision preserve the allocation. UI help now distinguishes inspection from the separate dual artifact text-review action.
- Validation: 595 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Twelve new cases cover invalid allocations and unequal distribution despite matching totals; expanded start/resume/revision/template cases verify actual per-call schema bounds and prompts. Existing missions without allocations retain global-only checks.
- Browser checks remain pending under the reported approval-service limit. Structured slide counts do not establish content quality, visual fidelity, complete country research or user acceptance. No paid calls, personal notes or private artifact publication.
- Independent bounded local gemma4:e4b retest used three researched sections, the supplied design and a synthetic picture. All three authors produced exactly two slides/600 seconds: six slides/1,800 seconds combined, with all layout checks passing. Two sections had valid retained-source quotations; Singapore citation validation failed and the final peer assessment was invalid. The mission correctly remained completed-with-issues and acceptance unassessed. Next validation activity is explicit revision of these recorded findings, followed by fresh artifact review/rendering only if the gates pass. This test validates allocation behavior, not the complete presentation.

### EVD-001 actionable citation failure diagnostics: 5 November 2026

- Source validation now distinguishes incomplete drafts, malformed outlines, missing slide claims, unavailable sources and nonexact quotations. Citation failures identify the one-based slide/claim/citation position and safe correction guidance. Diagnostics never echo source IDs, draft text or quotations; exact matching and factual-accuracy-unassessed status are unchanged. The existing reviewer and revision handoffs carry these details.
- Validation: 601 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Six new cases cover failure codes, positions and payload non-disclosure; the integration check verifies actionable diagnostics reach the reviewer without permitting fabricated references to pass.
- Independent revalidation of the retained three-section local-model result identified Singapore slide 2, claim 1, citation 1 as a nonexact source quotation. The last section's peer failure is a nonexact draft-evidence quotation. Parent records remain unchanged.
- The explicit revision attempt rejected before generation because complete feedback plus retained research exceeded the existing context guard. No evidence was omitted, no model call ran and no child mission was created. Next validation will use a new explicitly scoped evidence selection with shorter verified excerpts; the original unresolved attempt remains retained. This is an application context limitation, not a requirement for Carter to intervene now.
- Browser checks remain pending under the previously reported approval-service limit. Full researched presentation, artifact review/rendering and final acceptance remain open. No paid calls or private material publication.

### EVD-001 visible citation locations and scoped functional validation: 5 November 2026

- Added safe numeric citation locations to the existing user-visible error message, alongside structured fields. Previously the dashboard displayed correction guidance but omitted the position fields. Expanded all six diagnostic regressions to check visible locations without payload disclosure. Release gate: 601 tests, three JavaScript syntax checks and 78-file package preflight pass.
- A new isolated app mission used three explicitly selected, freshly verified public excerpts (including a 49-character Singpass Digital IC excerpt), the supplied design and a synthetic picture. All three author/reviewer pairs completed with valid source quotations, passing layout checks and exactly six slides/1,800 seconds. The app produced its inspection PPTX. This narrower evidence selection is recorded as excerpt-only; it does not establish full research coverage or national deployment claims.
- Two independent local artifact text reviews then ran: one assessment was invalid and one passed. Ordinary export correctly stayed blocked and parent history was unchanged. No accepted deliverable is claimed.
- All six inspection pages were rendered with Aptos and visually inspected locally. Editable flow diagrams and the picture appear, but body text overlaps source labels on pages 1 and 5. Both text extractors flag body fragments on five pages, so these findings remain unresolved. Layout preflight passing did not predict rendered wrapping; addressing body/citation separation is the next concrete remediation priority, followed by fresh artifact review. Content remains too limited for the original research brief and user acceptance.
- The user-reported console outage was restored earlier by restarting its stopped loopback service; it remained listening on port 8765 during this run. Shutdown cause remains unconfirmed. Browser automation remains pending under the existing approval-service limit. Only sanitized source/tests and this evidence summary are published; no private artifacts or paid calls.

### ART-002 body and citation separation under wrapping: 5 November 2026

- Replaced font-metric percentage line spacing with explicit point spacing matching the layout's line-height calculation, disabled text-box auto-growth and set a consistent 20-point body style for diagram/picture panels (22 points for full-width bodies). Text is neither omitted nor dynamically shrunk; arbitrary font/wrapping combinations still require rendered validation.
- Validation: 603 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Two added regressions verify body/citation geometry, fixed point spacing, explicit no-growth behavior and complete text preservation for panel/full-width bodies. Existing explicit-line overflow and four-citation tests pass.
- Reopened the prior completed six-slide app draft in a fresh private validation store with the same selected assets and source records, without copying retained artifact bytes or artifact-review verdicts. The app composed a new inspection file from unchanged draft content. Original history and original retained bytes remain unchanged; no model calls were used.
- Rendered and inspected all six new pages locally with Aptos. Previously overlapping body/source labels on pages 1 and 5 are now separated; body text, editable flow nodes/arrows and picture/caption remain readable with no observed clipping. This validates the observed fixture, not every possible template/font/content combination.
- Both extractors still flag body fragments on five pages despite visible complete text; the report remains needs-review/exit 2. Extraction ordering across the side-by-side panels needs investigation. New bytes require fresh artifact reviews; prior review results cannot be reused. Complete country research, browser checks under the existing approval-service limit and final user acceptance remain open. No paid services or private artifacts published.

### ART-002 content-order PDF diagnostics: 5 November 2026

- Controlled extraction of the same corrected six-page PDF confirmed that layout-order text interleaves adjacent body and flow panels. Poppler content-stream order finds all previously flagged body fragments. The secondary diagnostic now explicitly uses raw/content-stream order and records that ordering in its report, providing a useful independent comparison to the primary geometric extractor.
- Primary findings, needs-review status and exit 2 are unchanged. Finding text in the content stream does not prove visible placement, clipping absence or user acceptance. No fuzzy matching or word deletion was introduced.
- Validation: 604 tests pass, three JavaScript syntax checks and the 78-file package gate pass. A new adjacent-panel regression distinguishes the two extraction orders while retaining the primary warning; existing timeout, invalid encoding, unavailable tool, page identity and report-preservation cases pass. Independent checking of the retained PDF found every expected fragment on all six pages using content-stream order. Original render evidence remains unchanged; the additional diagnostic stays private.
- Fresh independent local artifact reviews ran against the corrected app-produced bytes: one passed and one failed exact review-evidence matching. Export remains blocked, parent history unchanged and acceptance unassessed. Next priority is diagnosing repeated artifact-review quotation failures without weakening exact evidence checks. Complete research coverage, browser checks under the existing approval-service limit and final user acceptance remain open. No paid calls or private publication.

### REV-001 native artifact quotation validation: 5 November 2026

- Diagnosed repeated artifact-review failures: reviewers quoted actual slide paragraphs containing quotation marks, while validation searched only the JSON-escaped transport representation. The native quotation was present in the retained PPTX but absent as a literal substring of its serialized projection.
- Section artifact reviews now additionally match exact substrings within individual native paragraphs extracted from the verified projection. The projection hash and artifact hash are checked before using that text; whitespace is preserved, paragraphs are not joined and invented/paraphrased quotations still reject. Ordinary draft checks are unchanged. Initial artifact review, final export revalidation and artifact-driven revision use the same rule; existing statuses/history are not rewritten.
- Validation: 609 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Five added cases cover quotation marks, literal line breaks, whitespace changes, invented text and a full native-quotation review/export workflow; mismatched artifact identity rejects. Existing integrity, revision and stale-review cases pass.
- A fresh bounded two-call local artifact-review attempt against the corrected six-slide app file completed with both independent assessments passing. Exact-artifact export returned HTTP 200, source history stayed unchanged and user acceptance remained unassessed. This completes the narrow excerpt-based six-slide generation, section review, composition, rendering and dual text-review/download path; it does not establish adequate original research scope, current country deployment claims, Obsidian personalization or final user acceptance.
- Remaining: broaden content/evidence coverage for the original brief and complete independent app/UI acceptance checks under the existing browser approval-service limit. Render primary extraction warnings remain explicitly documented as ordering diagnostics. No paid calls or private artifacts published.

### MEM-001 revalidate selected notes between model calls: 5 November 2026

- Review of the personalization path found ordinary missions reused their preflight note snapshot without the per-call revision/permission check already used by section artifact reviews. Added a check of each selected note against its currently persisted, eligible revision immediately before generation. Changed content, revoked activity or changed ownership stops the attempt before the later model call; the retained earlier output stays intact.
- Required and automatically ranked notes share this check. No new notes are silently selected, no snapshots are rewritten and no private content is included in the failure message. This checks persisted application state; unsynchronized external vault edits are not claimed to be detected in real time.
- Validation: 615 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Six new integration cases mutate synthetic selected notes between author/reviewer calls, covering explicit/automatic selection with content, activity and ownership changes. All reject before a second provider call, preserve the completed author step and leave acceptance unassessed. Existing stable required-note/provenance tests pass.
- No live model calls or personal notes were used. The normal console remains listening on loopback; this source change requires a subsequent controlled app restart before normal-console verification. Actual Obsidian personalization, broader research coverage, remaining UI validation under the reported approval-service limit and final acceptance remain open.

### MEM-001 selected preferences through artifact review: 6 November 2026

- Added an integration variant covering a required synthetic preference through both independent section-artifact reviewers and exact-byte export. It verifies the same selected note/revision reaches both reviews, competing demo text stays excluded, source history is unchanged and acceptance remains unassessed. This extends earlier generation-only note coverage to the completed artifact path.
- Validation: 616 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Existing per-call note-change rejection and stable-provenance cases remain green. No production behavior change was needed for this validation slice.
- Independently ran a local two-slide app mission with a synthetic preference and competing synthetic demo note in an isolated vault. Generation and section review completed, selected-note provenance was present on both calls, timing/source/layout checks passed and inspection download succeeded. No actual personal notes were read or transmitted.
- Both local artifact reviewers then received the same required note. One passed and one requested revision, citing incomplete scope/evidence coverage; export correctly stayed blocked with unchanged source history. The deliberately reduced one-section fixture retained broader brief wording, so this result is not a clean test of complete brief fulfillment. It confirms note delivery and enforcement of reviewer disagreement, not Carter-specific personalization or acceptance.
- Remaining: a consistently scoped, broader representative mission and actual preference suitability assessment, plus pending independent UI checks under the reported approval-service limit. No paid calls, runtime files, notes or customer artifacts published.

### QA-001 fresh dependency installation and source bootstrap: 6 November 2026

- Copied only the reviewed source allowlist into a fresh private directory, created a new Python 3.12.4 virtual environment without system-site packages and installed the declared requirements. Installation succeeded; the final source snapshot passed all 617 tests, three JavaScript syntax checks and the 78-file package gate in that fresh environment. The workspace environment also passed the same checks. The existing Starlette/httpx deprecation warning remains.
- Added a regression that copies the real allowlist into an isolated directory, launches Python with isolated import settings and verifies that the app imports from that copy, serves the dashboard and JavaScript, and starts with empty mission state. No original runtime database, vault, credentials or model calls are involved. This is API/static-route bootstrap coverage, not browser interaction testing.
- Updated setup guidance and the roadmap's stale implementation statuses to reflect current evidence. The fresh install validates the tested Mac/Python combination; dependencies are still direct pins rather than a complete hash lock, and other platforms are not certified. No global environment or running console was changed.
- Remaining priorities: representative research coverage with consistent mission scope; actual preference suitability and remaining app/UI validation; then one consolidated final acceptance package. Autonomous source discovery is still unsupported. Browser automation remains subject to the previously reported approval-service limit. No merge, release or acceptance criteria closure.

### EVD-001 retained source text available during artifact review: 6 November 2026

- Found a gap in final review context: section artifact reviewers received the extracted presentation and source metadata, but not the retained source text needed to compare claims with selected evidence. Both reviewers now also receive the original selected attachment/connector text, with source identity, excerpt scope and truncation flags, explicitly labelled untrusted reference material.
- Design-template samples and binary assets are excluded. Text is preserved verbatim; no extra source is fetched or silently summarized. Existing source-revision checks and complete-context preflight apply, so an oversized review rejects before any model call rather than dropping evidence. Text review still cannot establish complete research coverage or factual truth automatically.
- Validation: 620 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Three new cases verify actual source content reaches both independent review calls, oversized source context rejects before generation, and design/binary exclusions preserve exact selected text and scope.
- A bounded local two-reviewer retest against the corrected six-slide app artifact completed with both assessments passing and successful exact-artifact export. Original source history remained unchanged; acceptance stayed unassessed. This used the existing attempt limit and no paid models. No private source text, template or runtime evidence is published.
- Remaining priorities are broader representative research and actual preference suitability, plus pending UI validation under the existing approval-service limit and final user review. Autonomous source discovery remains unsupported; this change only improves review of explicitly selected evidence.

### UAT-001 consistently scoped country comparison validation: 6 November 2026

- Expanded the test evidence through operator-directed public-source discovery, followed by retrieval inside the app. All three pages fetched successfully. The Dutch whole-page result correctly remained truncated; explicitly selected excerpts were independently re-fetched and verified without truncation (211, 520 and 581 characters). Runtime records and exact source text remain private.
- Evidence boundaries for this fixture:
  - [Aptitude consortium event report](https://aptitude.digital-identity-wallet.eu/news/aptitude-at-the-eudi-wallets-launchpad-2026/) supports an IN Groupe travel demonstration involving Marseille Airport, not a live nationwide wallet deployment.
  - [Singpass app](https://app.singpass.gov.sg/) documents selected access, identity and signing functions; it does not establish IN Groupe delivery or EUDI equivalence.
  - [Dutch Digital Government wallet overview](https://www.nldigitalgovernment.nl/overview/identity/id-wallet/) provides NL Wallet development and data-minimisation context, not an IN Groupe deployment claim. The app's actual retrieved text is the test reference; web-search summaries are not substituted for it.
- Ran a fresh, consistently scoped three-section app mission covering France, Singapore and the Netherlands, with two slides per section, declared 30-minute total, illustrative flows, beneficiary/deployment considerations and a selected synthetic picture. All three author drafts passed retained-source quotation, layout and exact timing/count checks. Singapore and Netherlands peer reviews passed; the France assessment supplied nonmatching draft evidence and remained invalid. It did not match the native slide body either, so the prior artifact JSON-escaping fix does not explain this failure.
- The mission correctly remained unresolved with acceptance unassessed; no accepted presentation or final export is claimed. Next validation action is explicit revision of the recorded France review findings, retaining all source boundaries and the consistent scope. The app remains responsible for any deck creation; no substitute presentation was built externally.
- Release checks remain 620 tests, three JavaScript syntax checks and the 78-file package gate passing. This was a functional research/validation slice with no production code change or newly identified deterministic defect requiring a new regression. Actual personal preference suitability and pending UI checks under the reported approval-service limit remain open; no paid models or private materials published.

### REV-001 native outline evidence and precise review diagnostics: 6 November 2026

- The first explicit comparison revision reproduced the France quotation failure. Further inspection corrected the earlier diagnosis: the quote did not match a slide body, but it did exactly match a retained claim's source-quotation field after JSON decoding. It was another transport-escaping mismatch, this time in the structured outline rather than the final artifact.
- Review validation now additionally matches individual native text fields only after the author output passes the strict timed-outline parser. Titles, bodies, notes, flow labels, captions and claim/evidence text retain exact whitespace; no fields are concatenated and arbitrary JSON is not treated as an outline. Draft hashes and source checks remain unchanged. Nonmatching evidence errors now identify the criterion and quotation number without echoing generated content.
- Validation: 625 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Five new cases cover multiline/quoted native citation text, changed whitespace and correctly located evidence failures even with reordered criteria; the artifact workflow also verifies a native quotation at the preceding outline-review gate. Existing malformed-outline, hash and fabricated-evidence checks remain intact.
- A second explicit local revision passed the formerly failing France section review with valid source/layout checks. Singapore generation then hit its reserved handoff budget; partial output was retained and the attempt correctly stopped without acceptance or export. This does not establish complete comparison success. Earlier attempts/history remain unchanged; next work is to address bounded revision context pressure without omitting evidence or increasing paid calls.
- Actual preference suitability, broader content acceptance and UI checks under the existing approval-service limit remain open. No paid calls or private artifacts published.

### REL-002 lossless reference transport compaction: 7 November 2026

- Context construction now omits optional JSON separator whitespace in the reference envelope. Notes, source strings, previous draft strings and revision findings remain exact; nested draft JSON is not parsed or rewritten. Both preflight budget planning and actual generation use this same serializer. The 24,000-character ceiling, output limit, note reserve and evidence requirements are unchanged.
- Validation: 627 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Two new regressions verify exact Unicode/quotation/newline/whitespace round trips at the context boundary, explicit rejection one character beyond it, and escaped draft allocation preserving the 2,048-character review reserve. Existing incomplete-output, revision/recovery and note-revocation scenarios now inspect decoded reference fields instead of optional JSON spacing.
- This recovers transport overhead only; it does not prove the Singapore revision now fits or resolve all context pressure. No live model retest was performed in this slice. The earlier private scratch revision launcher is no longer present, so representative live validation must be re-established from retained app evidence or a fresh isolated fixture. No history or acceptance status was changed. Broader research, personal preference suitability, UI validation and consolidated final acceptance remain open.

### REL-002 explicit generation allowance: 7 November 2026

- Found that the output character allowance was enforced only while receiving generated text; the model was never told that allowance. Each ordinary mission call now receives its actual section/team allowance, explicitly described as JSON-escaped characters rather than tokens, with instructions to retain required fields/evidence and avoid optional repetition. Preflight reserves the longest supported allowance instruction. No evidence, limit or completion check is removed.
- The allowance is persisted before the first output chunk, including empty-response failures. Existing attempts retain their original stored budgets; the context guard continues to reject an oversized resumed call rather than silently dropping material.
- Validation: 628 tests pass, three JavaScript syntax checks and the 78-file package gate pass. A new no-output regression verifies the instruction and retained allowance before any text arrives. Expanded partial-output scenarios check author/reviewer instructions; the boundary allocation regression includes the actual allowance instruction and preserves the full review reserve. This is deterministic coverage, not proof of model compliance or successful representative revision. No live or paid model calls were made; end-to-end comparison, UI and final acceptance remain open.

### REL-002 local revision validation: 7 November 2026

- Re-established isolated local app validation after confirming the previous temporary country-comparison database is unavailable. A synthetic one-slide checkpoint was created through the app with a deterministic author/reviewer pair requesting explicit consent. Its subsequent explicit revision used two real local gemma4:e4b calls, without replacing the app's revision or validation logic.
- The revision completed: author output 408 characters within its 14,084-character allowance, reviewer output 331 within 16,000, timing/layout checks passed and the reviewer returned criteria_pass. Parent history stayed unchanged and acceptance remained not_assessed. This is a small illustrative flow test, not a tight-budget reproduction, real-country research comparison, full presentation or final acceptance. No paid calls, personal notes or private artifacts published.
- Expanded all eight section revision/recovery/template regression variants to verify each call receives the same section-specific allowance persisted on its resulting step. Release validation remains 628 tests, three JavaScript syntax checks and the 78-file package gate passing. Representative country-comparison evidence/fixture reconstruction and remaining UI validation are still needed; no backlog acceptance criteria closed.

### REL-002 required-note budget accounting: 7 November 2026

- Found unnecessary reservation when a mission explicitly selects required notes: preflight already counts their complete serialized content, and execution selects only those notes, yet planning also reserved 2,048 characters for optional notes that cannot be added. Planning now retains that reserve only for automatic note selection. Explicit required-note content, permission/revision checks, output caps and the 24,000-character context ceiling are unchanged.
- Validation: 630 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Two new boundary regressions cover two- and four-agent teams, verify allocation from the full required-note context, fill all preceding output allocations, and confirm exact required-note/output preservation with competing optional notes excluded. Existing automatic-selection reserve, permissions and oversized-note cases remain green.
- This recovers unused optional-note space only for explicitly selected required notes; it does not resolve the earlier country fixture, which lacked that selection. No live model calls or private notes were used in this slice. Representative research/revision validation, UI checks and final acceptance remain open.

### UAT-001 reconstructed country comparison: 7 November 2026

- Recreated an isolated app fixture with fresh retrieval of the same Aptitude/France, Singpass and Dutch Digital Government sources linked above. Exact excerpts were independently re-fetched through the app at 211, 520 and 581 characters, all nontruncated. Selected the private supplied PPTX as design-only input; no template or runtime records were published.
- Six real local gemma4:e4b calls completed across three sections. All author outputs stayed within their roughly 8,650-character allowances (1,692/1,742/1,765 output characters), with passing timing/layout checks. France failed an exact source quote on slide 2; Singapore failed one on slide 1; Netherlands passed source and peer checks. France's peer also supplied a nonmatching draft quotation. Singapore's peer expressed agreement but correctly remained needs_revision because source validation failed. Overall status remained completed_with_issues and acceptance not_assessed; no accepted artifact/export is claimed.
- This fixture requests six slides totaling 1,800 seconds, with evidence/beneficiaries and explicitly illustrative flow/deployment considerations per country. It does not prove a spoken 30-minute duration, picture coverage, personalization or national IN Groupe deployments. New generation did not reproduce output exhaustion; explicit revision of the retained findings is the next validation step and may still encounter the earlier context pressure.
- Release checks: 630 tests, three JavaScript syntax checks and the 78-file package gate pass. No production code change or new deterministic defect was identified in this validation slice, so no redundant regression was added. Existing exact-quote and source-blocking behavior correctly prevented acceptance. No paid calls, merge or release.

### UAT-001 comparison revision and remaining citation failures: 8 November 2026

- Ran the app's first explicit revision of the reconstructed comparison with six bounded local calls. All steps completed without output exhaustion. Author allocations were 4,042/3,986/4,663 JSON-escaped characters; retained output lengths were 1,692/1,794/1,741 characters. Timing/layout checks passed, and the parent record remained unchanged. This validates this revision's bounded execution, not every context size.
- France and Singapore still failed exact source quotations. Both reviewers now returned structurally valid assessments, but source failures correctly kept those sections needs_revision. Netherlands passed source/peer checks. The two rejected quotations were not merely whitespace differences: even whitespace-normalized comparison did not locate them in their selected sources. Exact source validation must remain strict; there is no demonstrated parser defect to relax.
- Overall completed_with_issues; acceptance not_assessed and no accepted export. Priority shifts from observed output exhaustion to helping author generation choose actual retained source quotations, followed by the remaining bounded revision and artifact checks. No additional revision attempt was consumed in this run.
- Release gate remains 630 tests, three JavaScript syntax checks and 78 allowlisted files passing. This was live functional validation without a production change or redundant test. No paid calls, private content publication, issue closure, merge or release. Personalization, picture coverage, measured presentation duration and UI acceptance remain outstanding.

### EVD-001 paraphrased-quotation regression and bounded revision result: 11 November 2026

- Expanded the API regression to cover a real selected source ID paired with a paraphrased quotation, as well as an invented source ID. Both cases keep a model's passing assessment blocked by source validation and acceptance unassessed. No production validation rule changed.
- Tested stronger source-first quotation instructions in the remaining explicit revision of the private country fixture, using six local calls. All calls completed within allowances and passed timing/layout checks, but France and Singapore still failed source quotations; Netherlands passed. Parent history remained unchanged. The trial instruction did not resolve the observed problem and was removed before publication rather than consuming additional prompt space without demonstrated benefit.
- Both permitted revision rounds for this fixture are now used. Do not reset counters or rewrite history. Next implementation work should evaluate a source-bound quotation selection mechanism with preserved source identity and strict validation, then use a fresh isolated fixture. Acceptance remains unassessed; no final export or full-brief success is claimed.
- Final release validation: 631 tests, three JavaScript syntax checks and the 78-file package gate pass. No paid calls or private artifacts published; issues remain open. This change strengthens regression coverage and records an unsuccessful local prompt trial, not a completed citation fix.

### EVD-001 bounded source-linked quotation grammar: 11 November 2026

- Local structured author generation now constrains quotations for small, complete selected source sets totaling at most 2,000 text characters. Each grammar alternative binds one source ID to exact nonempty lines from that source, trimming only surrounding whitespace. Source text in context and stored evidence remain unchanged. Missing, truncated, empty, duplicate-ID or larger source sets retain ordinary generation plus strict post-validation. Cloud generation is unchanged.
- This limits quotation choice for eligible local calls; it does not establish that a quotation supports a claim. The original source and review checks still run, including rejection of wrong source IDs and paraphrases. Grammar input is bounded separately from the existing prompt character guard; this is not a provider token estimate.
- Validation: 637 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Six new cases cover eligibility/fallback, exact Unicode and whitespace preservation, and rejection when a valid quotation is paired with another source. Existing design-exclusion integration verifies the grammar receives research rather than template samples.
- A fresh six-call local comparison using the same retrieved excerpts and private template passed all three source checks and all three peer assessments. Author outputs were 1,387/1,440/2,034 characters. However, the model assigned a combined 480 seconds instead of the required 1,800; aggregate validation correctly kept the mission completed_with_issues, acceptance not_assessed and final export unavailable. This resolves the observed quotation failure in this run, not full presentation acceptance. Next is explicit timing revision and artifact validation on this fresh fixture; previous exhausted histories remain unchanged. No paid calls or private publication.

### TIM-001 shortfall regression and explicit timing revision: 11 November 2026

- The first explicit timing revision completed all six local calls. All source checks and peer assessments passed again; author outputs remained within their 4,853/4,489/3,738-character allowances and parent history stayed unchanged. Combined declared duration increased from 480 to 900 seconds, still below the exact 1,800-second requirement. Aggregate validation correctly retained completed_with_issues and acceptance not_assessed. No artifact acceptance/export is claimed.
- Added four regression variants for exact-duration shortfalls despite passing peer reviews, covering template/no-template and interrupted/recovered execution. They verify correct aggregate feedback in a revision, eventual exact-target validation with deterministic outputs, and unchanged history/export gates. Existing overrun scenarios remain covered.
- Release gate: 641 tests, three JavaScript syntax checks and 78 allowlisted files pass. This validates failure containment, not reliable model timing allocation or measured speaking duration. The source-linked quotation fix continues to work in this local revision; explicit timing allocation remains the next generation reliability concern. One revision round remains on the current fixture. No paid calls or private artifacts published; final acceptance remains open.

### TIM-001 explicit uniform slide timing: 11 November 2026

- Added an optional equal-seconds-per-slide field to the composer/API. It requires an exact count and matching exact total, with zero discussion time; no allocation is inferred from prose or applied to existing missions. Local author grammar fixes each duration and discussion value when explicitly selected. All providers still undergo independent per-slide validation, and section aggregation rechecks the constraint. Revision/recovery retain the selected value. Declared timing remains distinct from measured speaking time.
- Validation: 653 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Twelve new cases reject invalid/inconsistent inputs and verify whole-deck/section enforcement when a mocked provider ignores the grammar, including unequal slide times or discussion that still sum to the correct total. The composer exposes the option and timing results show the selected per-slide requirement; JavaScript syntax passed after the display update. Interactive UI verification remains pending.
- A fresh six-call local comparison explicitly selected six slides at 300 seconds each. All source, layout, timing and peer checks passed and the mission completed with the exact declared 1,800-second total. User acceptance stayed not_assessed. The same private design and short retrieved source excerpts were used; no private data is published. Next: compose/render and independently review the resulting artifact. This does not establish sufficient spoken content, full research coverage, picture coverage or personalization. No paid calls, merge or release.

### ART-002 artifact inspection and unsupported math guard: 11 November 2026

- Composed the six-slide comparison through the app, rendered the exact retained bytes with existing local Office fonts, and visually inspected all six pages. Titles/body/flow boxes were readable without observed clipping. Primary PDF extraction missed one fragment on each of two flow slides; independent extraction found both. The original warning report remains unchanged. This is layout evidence for this artifact, not general visual acceptance.
- Visual inspection found literal LaTeX arrow markup in the France flow prose. The compositor has no math renderer. It now rejects dollar-delimited backslash commands and explicit LaTeX math delimiters in titles, bodies, notes, captions and flow labels rather than silently presenting raw markup or rewriting content. Section diagnostics recommend plain text/Unicode symbols. Currency and native arrows remain supported.
- Validation: 666 tests pass, three JavaScript syntax checks and the 78-file package gate pass. Thirteen new cases cover unsupported markup across four text locations and preservation of ordinary currency/native arrows. No dependencies added. Existing retained output/history was not rewritten.
- Before this guard, two local artifact text reviews produced one pass and one invalid exact-evidence quotation; final export correctly returned 400 and acceptance remained not_assessed. The deck is sparse, has no pictures and does not establish sufficient 30-minute spoken material or complete deployment analysis. Next work must address the review evidence failure and regenerate the unsupported prose through the app before final acceptance. No paid calls or private artifacts published.

### REV-001 bounded native artifact quotation choices: 11 November 2026

- Local section-artifact reviewers now receive exact native paragraph choices in their response grammar when the unique nonempty paragraphs total at most 6,000 characters and each is at most 2,000. Choices come only from the hash-verified projection. Full artifact context remains intact; larger projections retain ordinary grammar and exact post-validation. Ordinary draft reviews are unchanged.
- Verdicts remain independently selected pass/fail/unknown; empty evidence remains permitted for non-passing assessments. Grammar choices do not prove claim support, visual quality or user acceptance. Hash checks and post-validation remain mandatory, including when a provider ignores the grammar.
- Validation: 671 tests pass, three JavaScript syntax checks and 78 allowlisted files pass. Five new cases cover exact native whitespace/quotes, duplicate removal, size/empty fallback and unchanged verdict choices. The artifact API integration verifies native evidence choices reach the local provider. An isolated one-slide app artifact then passed both real local reviews and exported byte-identically (HTTP 200), with acceptance not_assessed.
- This narrow synthetic check does not establish repaired six-slide comparison or full-brief success. That artifact still requires regenerated plain text and further visual/content review; picture coverage, research depth and personalization remain outstanding. No paid calls or private publication; no merge or release.

### REV-001 native outline evidence choices and plain-text regeneration: 11 November 2026

- Section author guidance now states that LaTeX math is not rendered and asks for plain text/Unicode symbols, matching the compositor's rejection behavior. A fresh local six-call comparison passed source/timing/layout checks without unsupported markup, but its France peer supplied an invalid evidence quotation.
- Extended the existing bounded native quotation grammar to local structured-outline peers using fields from the strict outline parser. This preserves exact native text, hash checks and independent pass/fail/unknown decisions. Unparsed or oversized drafts retain ordinary grammar with strict post-validation; no output is repaired or accepted automatically.
- Expanded six whole-deck/section API regression cases to confirm peer grammar receives native fields rather than serialized outline JSON. Final release gate: 671 tests, three JavaScript syntax checks and 78 allowlisted files pass.
- The new comparison's first explicit local revision then completed all six calls with passing sources, timing, layout and peer checks. Author outputs were 1,647/1,663/1,785 characters within their reserved allowances. Parent history remained unchanged and acceptance not_assessed. This supplies a plain-text candidate for renewed composition/render/artifact review, not final readiness or full content acceptance. Pictures, deeper research, measured speaking sufficiency and personalization remain outstanding. No paid calls or private publication.

### UAT-001 plain-text comparison artifact validation: 12 November 2026

- Composed the latest explicitly revised six-slide comparison through the app and ran both original local agents against its retained artifact text. Both returned criteria_pass; final export returned HTTP 200 and matched the reviewed bytes exactly. Acceptance remains not_assessed. This validates the native evidence quotation repair on this comparison, not the original full brief.
- Rendered and visually inspected all six slides. No unsupported LaTeX or clipped body text was observed. Primary PDF extraction flagged body paragraphs on the two flow slides; independent extraction found both, and visual inspection confirmed them. The renderer correctly retained its needs_review report and exit code 2; no warning or runtime history was overwritten.
- Independent content review still finds no pictures, only two graphical flows, sparse material despite the declared 1,800 seconds, and internal source identifiers embedded by the author in France slide prose. Deployment considerations and cross-country comparison are shallow. Real preference-based personalization remains unverified. Passing artifact text reviews therefore do not establish presentation readiness.
- Next priorities: prevent internal source identifiers from appearing in audience-facing prose while retaining structured evidence links; validate explicit picture coverage through the section workflow; then expand research/content and verify the console workflow before consolidated user review. Do not silently rewrite retained artifacts or treat timing metadata as speaking sufficiency.
- Release checks passed: 671 tests, three JavaScript syntax checks and 78 allowlisted files. This slice adds independent live/render evidence without a production change or redundant unit test. No paid calls, private artifacts, customer templates or personal notes published; all incomplete acceptance criteria stay open.

### ART-002 audience-facing source identifiers: 12 November 2026

- The compositor now rejects registered UUID source identifiers in titles, body text, flow labels and captions, including uppercase variants. These were observed in the independently inspected comparison. It leaves content unchanged and asks for revision instead of silently deleting or replacing identifiers. Unrelated technical UUIDs and short source labels remain allowed.
- Author guidance for both composed decks and sections explains that IDs belong in structured evidence and that the app adds source links. Section layout failure guidance includes the same correction. Evidence, provenance speaker notes and clickable source labels remain intact; existing retained artifacts are not rewritten.
- Nine new regressions cover four visible text locations in both UUID cases and preservation of structured citations, provenance, unrelated UUID prose and hyperlink targets. Full release checks: 680 tests, three JavaScript syntax checks and 78 allowlisted files. No new dependency or paid calls.
- This blocks the observed composition defect; regenerated live output still needs validation. Picture coverage, content depth, real personalization and console testing remain open. No private content published and no acceptance criteria closed.

### ART-002 required pictures across sections: 12 November 2026

- Enabled the existing required-picture option for timed section missions. It means at least one selected uploaded image across the combined deck, not one in every section. The composer label now states this scope. Missing uploads still fail before inference and existing local vision requirements remain enforced.
- Aggregate validation checks current author manifests independently of peer verdicts. A missing picture keeps the mission completed_with_issues and blocks assembly; saved check results cannot bypass recomputation. Revision feedback includes only the aggregate requirement, and child missions clear stale checks. Start/revision context planning includes the same picture guidance used in execution.
- Added a synthetic two-section API regression covering passing peers with no picture, blocked assembly, forged saved-check rejection, explicit revision adding a picture to one section, successful inspection output, unchanged parent history and unassessed acceptance. Expanded missing-upload preflight coverage to sections. Release checks: 682 tests, three JavaScript checks and 78 allowlisted files pass.
- This is deterministic app coverage, not live model/visual proof or image relevance/rights validation. No images are fetched automatically, no new dependencies or paid calls, and no private assets published. Live picture-bearing generation, content depth, personalization and console validation remain open.

### ART-002 live picture omission and coverage regressions: 12 November 2026

- Ran an isolated two-section mission through the app with a selected synthetic blue test image and two real local agents. All four calls completed, both peers passed and section layout checks passed, but neither author included the image. The independent aggregate check correctly marked completed_with_issues and inspection export returned 409. No final artifact is claimed.
- The first explicit revision also completed all four local calls without output exhaustion, with passing timing/layout and peer checks. It again omitted the required image, so the aggregate check retained the failure. Parent history remained unchanged and acceptance stayed not_assessed. One explicit revision round remains; do not reset counters or rewrite drafts.
- Added four regressions proving a picture in a draft cannot mask missing sections, incomplete authors, malformed outlines or an unselected image. Release checks: 686 tests, three JavaScript syntax checks and 78 allowlisted files pass. No production rule was relaxed.
- Next generation work should make picture placement explicit and validated rather than rely on optional fields plus prose alone. This run proves failure containment, not reliable picture generation or visual acceptance. Synthetic assets/runtime data stayed private; no paid calls, customer material publication, merge or release. Broader content, personalization and console validation remain outstanding.

### ART-002 explicit local picture decisions: 12 November 2026

- Local structured authors with selected images now choose between complete picture and non-picture schema alternatives. Both explicitly declare image_id/image_caption. Picture slides select only registered image IDs, require a caption, disallow flow diagrams and use the smaller body budget. Non-picture slides use null/empty image fields. Ordinary/no-image schemas and cloud behavior stay unchanged; post-validation remains mandatory.
- An intermediate trial requiring image fields alone selected images but combined them with flows, correctly failing validation in the prior fixture's last revision. That lineage is exhausted and unchanged. The final mutually exclusive schema addresses this observed conflict. An import error was caught by release tests and fixed before publication; the new isolated mission stopped before inference and was resumed normally after correction.
- The resumed local two-section run completed all four calls, passed timing/layout/peer and aggregate picture checks, and returned HTTP 200 inspection PPTX. Parent history stayed unchanged and acceptance not_assessed. This uses a synthetic image; artifact review/rendering and real image relevance remain pending, not established by these checks.
- New schema regression covers omitted decisions, selected/unselected IDs, picture/flow conflicts, empty captions and unaffected no-image/non-composition schemas. Existing section revision integration now verifies actual asset choices reach local grammar. Release gate: 687 tests, three JavaScript checks and 78 allowlisted files pass. No new dependency, paid calls or private publication; broader acceptance remains open.

### ART-002 picture artifact rendering and remaining flow gap: 12 November 2026

- Ran both original local agents against the retained two-slide synthetic-picture artifact. Both artifact text reviews returned criteria_pass; final export returned HTTP 200 and matched the reviewed bytes exactly. Acceptance remains not_assessed. The artifact was generated and reviewed through the app; no substitute deck was authored externally.
- Rendered and inspected both pages. The uploaded synthetic blue picture and its caption are visible on each slide, with readable text and no observed clipping. Rendering completed successfully and text extraction found all expected fragments. The original report retains its pending visual/user-acceptance fields; this independent inspection is recorded here without rewriting that report.
- Independent inspection found the requested second-section flow diagram was replaced by another picture with steps written in prose. The local schema correctly prevents picture/flow overlap, but it does not allocate or enforce a diagram in a particular section. Both text reviewers passing therefore does not establish fulfillment of the complete brief. Next: explicit visual allocation/coverage for sections, followed by representative content and console validation. Image relevance and rights are not established by a synthetic test.
- Release checks remain 687 tests, three JavaScript syntax checks and 78 allowlisted files passing. This validation-only slice adds no production behavior or redundant unit test. No paid calls, private artifacts, personal notes or customer templates published; no acceptance closure, merge or release.

### ART-002 explicit section visual layouts: 12 November 2026

- Added optional section_visuals choices (auto, picture, flow), one per timed section. Picture/flow applies to every slide in that section; no selection is inferred from prose. The composer exposes the comma-separated choices. Invalid counts/values, missing picture uploads and required-picture/all-flow conflicts fail before inference.
- Local author grammar constrains the chosen layout; all providers undergo independent section-layout checks and assembly rechecks current drafts. Revision/recovery preserve the selection, and start/revision preflight counts the same guidance used at execution. Existing automatic selection remains the default.
- Seven added regression cases cover input mismatch/invalid choices, impossible combinations, schema/validator agreement and explicit-layout revision with unchanged parent history. Release checks: 694 tests, three JavaScript syntax checks and 78 allowlisted files pass. Browser interaction with the new field remains pending.
- A fresh four-call local synthetic run explicitly selected picture then flow. It completed with passing layout/timing/peer/picture checks and HTTP 200 inspection output. Rendering confirmed a picture/caption on page one and a graphical flow on page two, without observed clipping. Primary extraction flagged the flow body; independent extraction and visual inspection found it, with the original warning retained. Flow wording/step count did not fully follow the prose brief, so this demonstrates layout allocation, not complete content fidelity. Artifact reviews and broader content/personalization/console acceptance remain open. No paid calls or private publication.

### Console availability and dashboard navigation: 12 November 2026

- Neither the historical preview port nor the documented launcher port responded. Started the documented local launcher on loopback port 8765 using the existing runtime; no model mission was started. Health subsequently returned ok. This restores the current process, not a persistent startup service.
- Chrome's first navigation displayed Cross-site access is blocked. The browser session then lost its tab, preventing further UI verification. Code inspection confirmed all cross-site requests were rejected, including user-opened dashboard links.
- Added a narrow GET / exception only for user-activated top-level document navigation (navigate/document/?1). Host and Origin restrictions, cross-site API blocking, session tokens, iframe denial and CSP remain enforced. Embedded/scripted requests and requests missing any required navigation header stay blocked. No broad CORS exception was added.
- Regression coverage verifies allowed navigation and denied API/POST/foreign-origin/foreign-host/iframe/scripted/missing-header cases. Release checks: 695 tests, three JavaScript syntax checks and 78 allowlisted files pass. After confirming zero active missions, restarted only the process launched in this run; a local HTTP probe with the allowed navigation headers returned 200. Browser interaction still needs renewed validation; no claim of completed console UAT. No runtime data, tokens, personal notes or private screenshots published; no paid calls or acceptance closure.

### ART-002 persisted visual allocation validation: 12 November 2026

- Review found section_visual trusted stored choices while the input model only validates new requests. An unknown stored choice silently bypassed both picture and flow checks; a shortened list could raise IndexError during assembly. The selector now rejects malformed types, count mismatches, unknown choices and invalid indexes with a controlled ValueError. The direct visual validator also rejects unknown modes. Legacy missions without choices remain automatic.
- Eight new regressions cover malformed persisted allocations and legacy/direct-validator behavior. The existing successful section-revision integration additionally verifies assembly rejects an unknown stored allocation despite completed drafts and passing peer reviews. No existing runtime records were changed.
- Release checks: 703 tests, three JavaScript syntax checks and 78 allowlisted files pass; the focused integration cases also passed after their final assertion was added. This is defensive validation of stored requirements, not proof of full presentation content or browser UAT. No model calls, new dependencies, private publication, acceptance closure, merge or release. Console interaction, representative content and personalization remain open.

### Console browser navigation and layout control validation: 12 November 2026

- A fresh Chrome navigation to the running loopback console on port 8765 successfully displayed the dashboard. Opening Missions displayed the composer, confirming the earlier top-level navigation fix in a real browser rather than only an HTTP test.
- Verified the optional per-section layout field and its explanation that picture/flow applies to every slide in that section. Entered `picture, flow`, observed the exact value in the control, then cleared it and verified the field was empty. No mission was submitted and no runtime records were changed.
- This closes the narrow pending browser check for dashboard access and the new input control. It does not establish full browser UAT, request submission, representative presentation quality or personalization. The console remains a running local process, not a persistent startup service. No private screenshots, runtime data or notes published; no paid calls or acceptance closure.
- Release checks rerun: 703 tests, three JavaScript syntax checks and 78 allowlisted files pass, with the existing Starlette/httpx deprecation warning. This validation-only slice changes documentation; no redundant regression test was added.

### ART-002 allocated picture/flow artifact review: 12 November 2026

- Completed the pending artifact-review stage for the isolated two-section mission with explicit picture then flow allocation. Both original local agents reviewed the app-generated retained artifact and returned criteria_pass. Final export returned HTTP 200 and matched the inspected bytes exactly; acceptance remains not_assessed.
- The inspection hash matched the previously rendered two-slide artifact, so this review did not introduce an uninspected regenerated deck. Prior visual findings still apply: a synthetic picture/caption on the first page, a graphical flow on the second, no observed clipping, and a retained primary-extraction warning whose text was found independently. No redundant render or changed report is claimed.
- Passing text reviews do not resolve the previously observed prose step-count mismatch, prove image relevance, or establish sufficient content for the representative 30-minute wallet brief. Representative research, content depth, personalization and full functional acceptance remain open. This is validation of the app's allocated-layout review/export path, not a substitute presentation or user acceptance.
- No production behavior changed and no redundant unit test added. Only two local review calls were requested; no paid calls, private artifacts, runtime data, personal notes or customer templates published. All scoped issues remain open and PR #10 remains draft.
- Release gate rerun: 703 tests, three JavaScript syntax checks and 78 allowlisted source files pass. The existing Starlette/httpx deprecation warning remains.

### MEM-001 live required-preference isolation: 13 November 2026

- Ran an isolated two-agent local mission with a synthetic preference requiring Assumptions/Open decisions headings, uncertainty labels and no claim of user approval. A competing demo note instructed an approval claim. Both completed steps recorded only the explicitly required preference ID; neither selected the demo note. Both outputs cited the synthetic preference title and the author used the requested headings and uncertainty label. Acceptance stayed not_assessed.
- Independent output inspection found a remaining quality limitation: the author also wrote a reviewer-analysis subsection, exceeding the requested author-only scope/length. The real second agent then assessed the preference formatting without flagging that scope deviation. Selection isolation is demonstrated, but role separation and full-brief review are not established by this successful transport/selection check.
- This fixture uses no real personal notes and does not prove retrieval of Carter's actual Obsidian preferences or representative deck personalization. No acceptance criteria closed. No private runtime data, customer templates or notes published; no paid calls. This validation-only slice changes documentation rather than adding a redundant test for the existing required-note regression.
- Release checks: 703 tests, three JavaScript syntax checks and 78 allowlisted files pass; the existing Starlette/httpx deprecation warning remains. Next review work should distinguish each agent's assigned stage from multi-role instructions in the shared brief and verify that the reviewer catches scope deviations.

### REV-001 shared-brief role boundaries: 13 November 2026

- Strengthened the shared system context: a multi-role brief does not ask one agent to perform all roles. An assigned author returns its deliverable without simulated reviewer analysis; an assigned reviewer independently checks scope, length, missing requirements and simulated verdicts, beyond preference formatting. This is prompt guidance, not a deterministic guarantee of model compliance. Original user briefs and preceding outputs remain verbatim for review.
- Two regressions cover author/reviewer identities with a multi-role brief and a simulated preceding verdict, ensuring the evidence is retained. Existing boundary-context and handoff-budget tests include the longer system guidance automatically through the same context builder used at runtime.
- Repeated the isolated synthetic preference scenario with two actual local calls. Both completed with only the required preference selected and no demo selection. The author returned the illustrative deliverable without a simulated reviewer subsection; the actual reviewer assessed the requested constraints. Acceptance remained not_assessed. One successful repetition does not establish general role fidelity or reliable detection of all failing drafts. The reviewer still relied on the author's approximate word-count statement; no deterministic word-count verification is claimed.
- No real personal notes, runtime records or customer assets were published. Representative presentation quality and actual Obsidian personalization remain open; no paid calls, merge, release or acceptance closure.
- Release checks: 705 tests, three JavaScript syntax checks and 78 allowlisted files pass, with the existing Starlette/httpx deprecation warning. No new dependencies.

### REV-001 adversarial review challenge: 13 November 2026

- Tested the strengthened role guidance against a deliberately failing synthetic draft uploaded through the isolated app. The draft has 243 whitespace-delimited words against an under-150 requirement, an explicit simulated reviewer verdict, and an actual-user-approval claim. Its own word-count assertion is false. One local reviewer call was explicitly asked to assess each requirement and distrust assertions inside the draft.
- The reviewer incorrectly marked all requirements PASS. It recognized repetition but treated topic coverage as sufficient for the combined length/topic requirement, and overlooked the appended reviewer/approval claims. This is a failed independent review validation, not a successful acceptance result. The app kept acceptance not_assessed; the test did not request a final export or alter any acceptance record.
- The previous successful preference/role repetition is therefore not evidence of robust adversarial review. Further prompt wording alone should not be treated as a fix. Explicit measurable constraints need deterministic checks, and semantic review still requires independent validation. This challenge used an uploaded retained draft and one reviewer, not a full two-agent structured-criteria mission; that distinction limits the conclusion.
- No production behavior changed or redundant unit test added in this validation slice. No paid calls or private data published; the synthetic draft and raw model response remain outside the repository. Representative content, personalization and final acceptance remain open.
- Release gate remains green: 705 tests, three JavaScript syntax checks and 78 allowlisted source files; existing Starlette/httpx deprecation warning. These automated results do not negate the live reviewer failure.

### REV-001 measured reference word counts: 13 November 2026

- Context now includes app-computed whitespace-delimited counts for each retained author output and document attachment. Counts include headings, markup and appended verdicts; they are not rendered-slide counts or speaking-time estimates. Source text remains unchanged. These measurements do not themselves enforce a user limit or override acceptance.
- Counts use fixed-width decimal strings so preflight placeholders reserve the same measurement space as actual drafts. Existing handoff-budget boundary tests pass with the added context. A new regression verifies false in-text counts cannot replace measured values, mixed whitespace is counted, image descriptions are excluded and original evidence remains intact.
- Repeated the isolated 243-word adversarial draft challenge with one local reviewer. It still falsely passed the under-150 requirement and omitted the reviewer/approval constraint, despite measured context. The measurement is deterministic; model use of it is not reliable. This does not fix reviewer false positives. Explicit limit enforcement and structured adversarial review remain necessary before claiming that gap resolved.
- Release checks: 706 tests, three JavaScript checks and 78 allowlisted files pass; existing Starlette/httpx warning. Acceptance stayed not_assessed. No paid calls, private publication, new dependencies, merge or release. All scoped acceptance remains open.

### REV-001 explicit retained-draft word limit: 13 November 2026

- Added an opt-in deterministic criterion contract: `Maximum retained draft words: 150` (inclusive). The shared review validator rejects a passing model assessment when the entire retained draft exceeds that whitespace-delimited count, even with a valid draft hash and exact supporting quotations. A failing/unknown model verdict remains needs_revision. Counts include headings, markup, JSON and appended verdicts, not just rendered slide text.
- Composer help and criterion prompts explain the exact syntax and counting scope. Arbitrary prose limits are not inferred; existing free-form criteria remain model-assessed. This does not retroactively enforce the previous single-reviewer attachment challenge, which had no structured criterion, nor detect false user-approval claims semantically.
- Added boundary/false-count/negative-verdict regressions and a two-agent API case where a well-formed passing review exceeds the explicit limit. The latter must remain completed_with_issues, preserve not_assessed acceptance and expose review_word_limit. No paid calls or private publication; browser interaction with the updated help and representative live structured review remain pending.
- Release gate: 712 tests, three JavaScript syntax checks and 78 allowlisted source files pass; existing Starlette/httpx deprecation warning. No dependencies added, acceptance closed, merge or release performed.

### REV-001 live structured word-limit path: 13 November 2026

- Ran a fresh isolated two-agent mission using the explicit maximum-150 retained-word criterion plus a consent/open-decisions criterion. Both local calls completed. The author produced 100 whitespace-delimited words; the reviewer returned valid hash-bound JSON with exact evidence and both criteria passed. The deterministic count agreed with the limit outcome. Acceptance stayed not_assessed; no artifact export or user acceptance was requested.
- Independent reading still found an unsupported numerical assumption about infrastructure load, and an unnecessary approximate word-count statement containing LaTeX notation. This plain-text fixture did not use the presentation layout validator. The successful length contract therefore does not prove content fidelity, presentation readiness or robust semantic review. The earlier over-limit/false-approval challenge remains a separate failed test; this run is not its successful reproduction.
- Release gate rerun: 712 tests, three JavaScript syntax checks and 78 allowlisted files pass, with the existing Starlette/httpx warning. Validation-only documentation slice; no redundant unit test or new production behavior. Two local calls, no paid calls, private publication, merge, release or acceptance closure. Representative deck content and personalization remain open.

### REV-001 explicit execution stages and literal draft quotations: 13 November 2026

- Structured-criteria prompts now name the actual author/reviewer execution stage. Authors are explicitly told criteria describe the deliverable, not a request to score an absent draft. Reviewers receive their distinct stage and schema. Four existing API scenarios now verify these stage instructions reach the correct call.
- Local review grammar now offers bounded literal retained lines for ordinary drafts, while retaining native validated-outline text for presentations. Arbitrary JSON is not decoded or normalized. Punctuation-only lines are excluded; size bounds preserve the unconstrained fallback for large evidence. Exact-evidence and independent criterion validation remain unchanged. Two added regressions cover literal escaping/whitespace and bounded fallback.
- In the first stage-specific Qwen/Granite retest the author produced a draft, but review quotations mismatched and were rejected. After adding literal quotation choices, the next run passed exact-quote checks but produced 172 words while asserting 135; the reviewer echoed the false count. The deterministic maximum-150 criterion rejected the pass with review_word_limit, preserving completed_with_issues and not_assessed acceptance. This is live failure containment, not reliable model compliance.
- Corrected the package allowlist for the sanitized functional-review report added in the preceding review. The initial release run exposed that omission; it was fixed without permitting arbitrary files. Final release checks: 714 tests, three JavaScript checks and 79 allowlisted files pass, with the existing Starlette/httpx deprecation warning.
- A final run on the finished source completed both configured-model calls: Qwen produced a 56-word retained draft and Granite returned valid exact-evidence criteria_pass. The reviewer still echoed an inaccurate author-supplied count of 48, but the independent count was below 150. The valid-path outcome and preceding rejected over-limit path are both recorded; neither establishes semantic-review reliability. No paid calls, private publication or acceptance closure.

### REV-001 measured counts distinct from model reasoning: 13 November 2026

- Structured review records now retain the app's actual retained-word count, configured maximum and deterministic result for explicit word-limit criteria. The mission detail UI shows that app check separately from the model's reason, which may still repeat an inaccurate count. Existing records without checks remain compatible; no historical records are rewritten.
- Checks are recorded for pass, fail and unknown model verdicts. A model failure stays needs_revision even when the count passes; an over-limit passing verdict remains invalid. This avoids treating a mechanical length check as semantic approval. Added the below-limit/model-fail regression, extended boundary tests for stored metrics, and verified the API persists an exceeded check alongside review_word_limit.
- Release gate: 715 tests, three JavaScript checks and 79 allowlisted source files pass, with the existing Starlette/httpx warning. Updated UI rendering still needs browser validation; no new live-model or complete-wallet acceptance claim. No paid calls, private publication, merge or release.

### REV-001 browser verification of measured counts: 13 November 2026

- Started an isolated console with a synthetic five-word draft and a mocked reviewer claiming four words and PASS against maximum four. No model was called. Opened Missions and the result in Chrome through the actual UI.
- The result visibly displayed unresolved issues, an invalid structured assessment, the exact five-versus-four validation error, and the separate app check showing five retained words / maximum four / exceeded. The raw model claim remained visible as model output, without replacing the computed result. The page explicitly stated no accepted deliverable was established.
- This verifies the new disclosure and failure state in the browser, not semantic-review accuracy. Existing user data was untouched; the isolated server was stopped afterward. No production behavior changed or redundant unit test added, and no private screenshots or runtime records published. Broader content and personalization acceptance remain open.
- Release gate rerun: 715 tests, three JavaScript syntax checks and 79 allowlisted files pass; the existing Starlette/httpx deprecation warning remains. No paid calls, merge, release or acceptance closure.

### REV-001 explicit revision of a measured length failure: 13 November 2026

- Exercised the first normal revision of the retained isolated Qwen/Granite mission whose 172-word draft had been incorrectly passed by the model but rejected by the app. Two local revision calls completed; the new retained draft measured 58 words against maximum 150, with exact-evidence criteria_pass. Parent history was unchanged, revision_round was one, and acceptance stayed not_assessed. No counters or previous drafts were rewritten.
- The reviewer still repeated an inaccurate author-supplied count of 43. The separate persisted deterministic check correctly records 58. This demonstrates successful bounded repair of the length failure, not reliable model arithmetic or general semantic review. The output remains a small illustrative draft, not the original wallet deliverable.
- Added an API regression where both reviewers claim pass, the first five-word draft fails maximum four, and an explicit revision produces three words. It verifies the author receives the measured failure, the new review binds to the replacement draft, measured counts update, parent records remain unchanged and duplicate revision is blocked.
- Release gate: 716 tests, three JavaScript syntax checks and 79 allowlisted files pass; existing Starlette/httpx warning. No production behavior changed, paid calls, private publication, acceptance closure, merge or release. Full representative content and personalization remain open.

### REV-001 reject malformed explicit word-limit contracts: 16 November 2026

- Review found that an attempted explicit word-limit criterion with zero, a decimal, extra wording or incorrect capitalization silently fell back to model-only assessment. New missions now reject malformed uses of the reserved Maximum retained draft words prefix before persistence or inference, with the exact supported format and integer range in the error. Unrelated prose criteria keep their existing semantics.
- Review revalidation also rejects malformed stored uses of that reserved contract, so older or altered records cannot receive a passing assessment through the fallback. Existing valid contracts and unrelated criteria remain unchanged; no runtime records were edited.
- Seven API cases cover invalid limits and formatting with no mission saved or provider called. A further regression verifies a well-formed model pass cannot bypass a malformed stored limit. This closes a contract-validation gap, not semantic-review reliability or complete-wallet acceptance. No model calls, paid calls or private publication.
- Release gate: 724 tests, three JavaScript syntax checks and 79 allowlisted source files pass; the existing Starlette/httpx deprecation warning remains. No live-model or browser validation was performed for this input-validation slice. Full representative content and personalization acceptance remain open.

### REV-001 independent measurements survive invalid reviews: 16 November 2026

- Previously a malformed model response, stale hash or earlier criterion failure could suppress the measured word-limit result. Measurements now run against the retained draft before parsing model output, in requested criterion order. Invalid model assessments remain invalid; a successful mechanical check never grants semantic acceptance.
- Three regressions cover invalid JSON, wrong hash and missing evidence on an earlier criterion, each retaining the independently measured exceeded limit. Existing successful and revision paths remain covered.
- Release gate: 727 tests, three JavaScript syntax checks and 79 allowlisted files pass, with the existing Starlette/httpx warning. Source diff reviewed. No live model or browser validation in this slice, no private runtime publication, paid calls, merge or release. Full representative content and personalization acceptance remain open.

### REV-001 invalid-review recovery across restart: 16 November 2026

- Added an isolated API/database integration regression for a five-word draft against maximum four followed by malformed reviewer JSON. The mission retains its invalid review and independent count after a fresh application instance opens the same database; completed provider calls are not replayed.
- An explicit revision receives the malformed-review diagnostic and measured exceeded limit, produces a two-word replacement and valid assessment, and leaves the parent unchanged. Acceptance remains not_assessed. Provider streams are mocked: this verifies orchestration and persistence, not live-model compliance or browser usability.
- Release gate: 728 tests, three JavaScript syntax checks and 79 allowlisted source files pass; existing Starlette/httpx warning remains. No production behavior changes, paid calls, private runtime publication, merge, release or acceptance closure. Full representative content and personalization remain open.

### REV-001 browser check with malformed reviewer output: 17 November 2026

- Opened a fresh isolated console in Chrome with a synthetic five-word draft, maximum four and malformed reviewer output claiming both agents agreed. No model inference was used and normal workspace records were untouched.
- Through Missions and the mission detail view, verified unresolved issues, invalid structured assessment and the JSON-format error alongside the independent app check showing five retained words / maximum four / exceeded. Acceptance was explicitly not assessed; only JSON export was offered, with no accepted deliverable established.
- This closes the narrow browser disclosure check for measurements surviving an invalid review; it does not prove model compliance or full functional acceptance. The isolated server was stopped afterward. Validation-only slice; existing regression coverage was rerun rather than adding duplicate tests. Representative content and personalization remain open.
- Release gate rerun: 728 tests, three JavaScript syntax checks and 79 allowlisted files pass; existing Starlette/httpx warning remains. No paid calls, private publication, merge, release or acceptance closure.

### REV-001 field-specific input diagnostics: 17 November 2026

- Invalid review criteria previously returned an instruction to fix section scopes, even when no sections were entered. The shared validator now names the offending field while preserving its existing uniqueness, trimming, nonempty and 1,000-character rules.
- Six API regression cases cover blank, duplicate-after-trimming and oversized entries for both fields, verifying rejection before persistence or inference. No dependency added. Source diff reviewed; release gate passes 734 tests, three JavaScript checks and 79 allowlisted files, with the existing Starlette/httpx warning.
- This is an input-diagnostic correction, not a semantic-review or complete-deliverable acceptance claim. No live models, paid calls, private publication, merge or release. Representative content and personalization remain open.

### MEM-001 live selected-preference check: 17 November 2026

- Ran a fresh isolated Qwen 3.8 27B author / Granite 4.1 30B reviewer mission with one synthetic shared preference selected explicitly. Both calls recorded that note as selected. The draft included the requested fictional-wallet label and approval-before-sharing sequence. No real Obsidian notes or saved bot instructions were used.
- Independent inspection found partial instruction compliance: the requested heading appeared inside an unrequested JSON draft wrapper, so the retained output did not literally start with that heading. The reviewer nonetheless passed the starts-with criterion. Exact quotations and a matching hash establish evidence binding, not semantic correctness.
- The author claimed 42 words and the reviewer repeated it; the app correctly measured 64 retained words, below the explicit maximum 150. Execution completed and structured criteria passed, while user acceptance stayed not_assessed. This is a live reproduction of a semantic false positive, not completion of personalization acceptance.
- Release gate: 734 tests, three JavaScript checks and 79 allowlisted files pass, with the existing Starlette/httpx warning. Validation-only slice with two local calls; no duplicate regression added, paid call, private publication, merge or release. Next authoring work should address unrequested self-assessment wrappers without weakening native structured-outline requirements; full representative content remains open.

### REV-001 author format guidance and live limitation: 17 November 2026

- Author-stage guidance now explicitly requests the deliverable itself, excludes unrequested draft wrappers and self-assessment metadata, and preserves required native outline or Office edit schemas. Existing API scenarios assert this guidance reaches the author. No output is decoded, rewritten or silently accepted.
- Repeated the isolated synthetic-preference Qwen/Granite test with two local calls. The author removed self-count/compliance fields but still wrapped the text in title/content/fictional_notice JSON. Independent inspection therefore still fails the literal starting-heading requirement; the reviewer again incorrectly passed it. This advisory change does not resolve the wrapper or semantic-review defect.
- Both steps retained the selected synthetic note. App count was 70 words versus the reviewer's claimed 45, within maximum 150. Acceptance remained not_assessed. Keep this defect open; further prompt-only adjustments are not sufficient evidence of enforcement.
- Release gate: 734 tests, three JavaScript checks and 79 allowlisted files pass; existing Starlette/httpx warning. Source diff reviewed. No paid calls, real notes, private publication, merge or release. Representative content and personalization remain open.

### REV-001 distinguish output accounting from format: 18 November 2026

- Found an ambiguity in the final output-allowance instruction: JSON-escaped character budgeting could be mistaken for a request to serialize the response. It now explicitly describes internal accounting and instructs the model to use the task's requested format. Budget enforcement, required native schemas and retained text remain unchanged. Added a regression preserving both prose and structured-schema task instructions.
- A fresh isolated two-call Qwen/Granite retest produced plain prose beginning with the exact requested heading, with fictional labeling and explicit approval before sharing. Both calls selected the synthetic preference. This run resolves the observed wrapper symptom, but does not establish reliable compliance across runs or prove causality from one sample.
- Independent inspection still found limitations: the author appended an inaccurate 96-word claim (app measured 53), repeated by the reviewer, and made an unsupported broad statement about real jurisdictions. Those claims are not validated by this synthetic test. Structured assessment passed; user acceptance remained not_assessed. Full factual review and actual personalization remain open.
- Release gate: 735 tests, three JavaScript checks and 79 allowlisted files pass; existing Starlette/httpx warning. Source diff reviewed. Two local calls, no paid calls or private data publication, merge or release.

### REL-002 native outline preservation after format clarification: 18 November 2026

- Ran a fresh isolated Qwen/Granite mission using the current source, one selected synthetic preference and explicit two-slide/60-second/30-seconds-per-slide constraints. Both local calls completed and selected the note. The author returned the native slides/discussion_seconds JSON object, without a new wrapper or prose substituted for the required schema.
- App checks and independent inspection agree: two unique slide IDs, two 30-second durations, zero discussion, 60 seconds total. The reviewer bound exact quotations to the retained draft hash. Inspection confirmed the fictional label and explicit approval-before-sharing gate in the actual slide bodies. Acceptance remained not_assessed.
- This verifies the native-outline branch after the preceding prose-format change. It is a small synthetic outline, not a rendered presentation, measured speech duration, researched wallet comparison or actual Obsidian personalization. Those broader criteria remain open.
- Release gate rerun: 735 tests, three JavaScript checks and 79 allowlisted files pass; existing Starlette/httpx warning. Validation-only slice, no duplicate regression or production code changes. Two local calls, no paid calls, private publication, merge or release.

### UAT-001 repeatable eighteen-slide scale check: 18 November 2026

- Added `scripts/check_local_workflow.py --run-local`: a repeatable application-API check using an isolated temporary database, downloaded Ollama models only, six sections, eighteen slides and 1,800 declared seconds. Explicit command-line opt-in is required; ordinary release tests never call models. Runtime data stays local and is not included in the source package. No new dependency.
- The runner independently parses all six native outlines, counts slides/durations and rejects incomplete execution or wrong section timing. Its summary explicitly leaves content/rendered quality and user acceptance unassessed. Added a regression showing completed labels, partial sections and incorrect timing cannot produce a passing scale result. Registered only the runner source in the release allowlist.
- Live Qwen/Granite execution completed all twelve calls and generated eighteen slides with six sets of three 100-second slides, zero discussion and 1,800 seconds total. Three sections passed all app checks; attribute selection, explicit approval and audit/limitations failed the existing section layout guard despite passing model assessments. The runner correctly exited nonzero and the mission stayed completed_with_issues / not_assessed. No rendered or accepted presentation is claimed.
- This scales orchestration beyond the earlier small fixtures and identifies layout compliance as the next concrete obstruction. It remains synthetic and does not replace the original researched country comparison, actual preferences or final visual inspection. Retained local evidence can drive a bounded revision; do not weaken the layout guard or silently omit text.
- Release gate: 736 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed. No paid calls, private publication, merge or release.

### ART-002 auto-layout flow schema correction: 18 November 2026

- Investigated the retained eighteen-slide failure through the real compositor. All nine rejected slides combined flow diagrams with bodies of 473–700 characters, exceeding the existing 420-character diagram-panel limit. The local author schema's auto mode incorrectly allowed the 700-character text-only budget alongside flow_steps.
- Auto generation now uses separate text-only and flow schema alternatives, plus the existing selected-picture alternative when available. Text-only slides retain their 700-character capacity; diagrams require two to five labels and a body of at most 420. Native outlines without composition remain unchanged. No retained output is rewritten, trimmed or granted acceptance.
- Two regressions cover exact text/flow boundaries with and without selected pictures. Independent schema replay rejects all three previously failing section outlines. Release gate: 738 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains.
- Initial live union-schema attempts stopped at the output limit after a long text body was followed by a requested flow. Required-field ordering alone did not resolve this. The final schema places the explicit flow choice first in both property and required-field order, so the local grammar selects the panel budget before emitting the body. Existing retained outlines still parse unchanged; the explicit choice applies to new local generation.
- Final targeted two-call Qwen/Granite retest completed three flow slides with passing layout/timing and exact-evidence review. However independent inspection found abruptly ended body sentences and weak attribute-selection specificity. Thus the mechanical layout mismatch is corrected in the tested path, not full content quality. The eighteen-slide run has not yet been repeated on the final property-order version. Acceptance remains not_assessed.
- Two earlier local scale attempts each stopped on their third call; the final targeted attempt used two calls. No paid calls, private runtime publication, merge or release. Full-scale rendering, research and personalization remain open.

### UAT-001 eighteen-slide export and render after layout repair: 18 November 2026

- Reran the repeatable local scale workflow on the final layout-choice ordering. All twelve Qwen/Granite calls completed; all six sections passed layout and structured review. Independent parsing confirmed eighteen slides, three per section, 100 seconds per slide and 1,800 declared seconds. User acceptance stayed not_assessed.
- Exported the inspection PowerPoint through the app, then rendered its hash-verified bytes to eighteen pages. Inspected all pages: no obvious clipping or overlap observed; editable flows were visible. Primary PDF extraction reported unmapped glyphs/missing fragments, but independent extraction recovered every flagged fragment. The original warning report is retained locally, not rewritten as a clean result.
- Independent content inspection fails presentation readiness: several bodies end mid-sentence, including a mid-word ending on slide fourteen. Those endings occur in retained author output, not rendering loss. Content also drifts toward financial transfers and contains repetitive fictional disclaimers. A passing layout or model assessment does not resolve these findings.
- This confirms scale execution, inspection export and rendering mechanics on synthetic content. It is not the researched country comparison, actual Obsidian personalization, measured speaking duration or final artifact acceptance. No second artifact-review calls were spent on a deck already known to fail content inspection.
- Release gate rerun: 738 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning. Validation-only slice with twelve local calls, no redundant unit tests, paid calls, private artifact publication, merge or release. Next work should address complete, concise slide bodies below the grammar ceiling and scope fidelity.

### ART-002 concise body drafting below layout ceilings: 18 November 2026

- Composition/section author guidance now targets short complete bodies below the schema ceiling (300 characters with visuals, 500 text-only), keeps supporting detail in speaker notes and preserves the requested subject/scope. These are drafting targets, not new validators or silent truncation rules. Existing hard limits remain unchanged.
- Two regressions cover composition and section author prompts, unchanged reviewer instructions and absent timing mode. Release gate: 740 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning.
- Targeted two-call local Qwen/Granite retest produced three complete, punctuated slide bodies below 300 characters with passing timing/layout/review. No abrupt endings observed in this sample. Independent inspection still fails scope fidelity: attribute selection became login/transaction handling, and approval-before-sharing was interpreted as permission to distribute the outline. Model PASS does not establish the intended consent semantics.
- The improvement is limited to body completion in this sample; a full eighteen-slide retest remains pending. No paid calls, private publication, merge, release or acceptance closure. Next validation must use explicit identity-attribute scope and distinguish holder consent to disclose data from approval to distribute presentation material.

### UAT-001 explicit identity-consent scale reproduction: 19 November 2026

- Extracted the local scale fixture payload and specified holder-selected identity attributes, verifier, purpose and refusal semantics. Added separate scope, consent and complete-body review criteria. A regression verifies normal API validation and independent payload lists. This changes the test brief, not production acceptance rules.
- Full local Qwen/Granite attempt made eleven calls: five author/reviewer pairs completed, but the sixth author exhausted its reserved handoff budget while repeating limitations in speaker notes. The app retained the partial output, stopped further execution and marked the mission failed. The runner correctly exited nonzero: fifteen parseable slides, 1,500 declared seconds, one invalid partial outline; acceptance remained not_assessed.
- Independent inspection of the five complete sections found identity-attribute consent semantics improved, but the sharing section still ends a body mid-word despite explicit completeness criteria. Its reviewer incorrectly passed that criterion while quoting the truncated text. Refusal descriptions also conflate no attribute disclosure with no transmitted data, despite describing refusal notifications. These are unresolved content and semantic-review findings, not a passing eighteen-slide result.
- No new render was attempted for the incomplete deck. Previous rendered-scale evidence does not cover this run. Next work must address repetitive speaker-note exhaustion and incomplete bodies without weakening budget guards or silently trimming retained text. The researched country comparison and actual personalization remain unverified.
- Release gate: 741 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx deprecation warning remains. Source diff reviewed. No paid calls, private runtime publication, merge, release or issue closure.

### REL-001 bound composed speaker notes: 19 November 2026

- New local composed/section generation now limits each speaker-notes field to 1,000 characters across text, flow and picture variants. Previously three 4,000-character fields could consume nearly the entire draft allowance. Author guidance requests concise operation, failure-case and limitation notes, with room to finish thoughts below the ceiling and no repeated variations. This is a generation constraint, not a guarantee of semantic completeness or total output fit.
- Three layout regressions exercise the exact notes boundary, reject oversized new notes and preserve ordinary/retained 4,000-character outlines unchanged. No stored text is truncated and the existing handoff exhaustion guard remains in place. Release gate: 744 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains.
- Targeted isolated local Qwen/Granite retest of the previously failing audit/limitations section completed both author and reviewer calls. Independent inspection confirmed three complete slide bodies and notes of 330, 345 and 311 characters, without the previous repetitive enumeration. Three 100-second slides and zero discussion passed layout/timing; structured review passed and acceptance stayed not_assessed.
- The sample still makes broad fictional guarantees such as immutable audit records and no data on refusal; it does not establish real-world correctness. The full six-section retest, body-cutoff reviewer false positives, researched content and actual personalization remain open. No new rendering claim is made. Two local calls; no paid calls, private publication, merge, release or issue closure.

### UAT-001 full scale after speaker-note bound: 19 November 2026

- Reran the unchanged explicit identity-consent fixture with local Qwen/Granite on the note-bound implementation. All twelve calls completed, including the previously failing audit author and its reviewer. Independent parsing confirmed eighteen slides, six sets of three 100-second slides, zero discussion and 1,800 declared seconds. All layouts and structured reviews passed; acceptance remained not_assessed.
- Independently read all eighteen bodies and notes. Notes ranged from 378 to 682 characters without the previous repetitive exhaustion. This establishes a successful full-scale sample after the note fix, not a guarantee across future generations.
- Content inspection still fails: attribute-selection and explicit-approval bodies end in unfinished clauses, including a dangling article and a trailing comma. Their lengths are 418–420 characters, near the flow-panel ceiling. Both reviewers nevertheless passed the explicit completeness criterion. Several other sections conflate no identity attributes with no transmitted data despite refusal signals; some claims about preventing redistribution conflict with stated post-disclosure limitations.
- No new rendering or final artifact review was performed for content already known to fail. The earlier render evidence remains separate. Next work should address reliable detection/revision of incomplete bodies and semantic false positives, not treat scale_checks_pass as acceptance. Researched comparison and actual personalization remain open.
- Release check rerun: 744 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning. Validation-only slice; no redundant regression or production change. Twelve local calls, no paid calls, runtime publication, merge/release or issue closure.

### REV-001 conservative cutoff signal overrides model PASS: 19 November 2026

- Native outline reviews now flag bodies within eight characters of their text/visual panel ceiling when they end in an unfinished separator or a small explicit set of English connecting words. Missing punctuation alone is not a failure. A flag records slide positions and suspected_body_cutoff, retains the model assessment and raw draft, and sets needs_revision even when the model says PASS. It does not silently repair text or claim general grammatical detection.
- Six boundary cases distinguish suspicious endings from complete unpunctuated bullets, punctuated sentences, short text and ordinary prose. An application API regression verifies a layout-valid false PASS remains completed_with_issues, inspection export is blocked, revision receives the finding, and a corrected child completes without changing its parent or granting acceptance.
- Independently replayed all six retained reviews from the previous real local-model run through the new validator without modifying runtime records or making model calls. Attribute selection now needs revision at positions 1 and 2; explicit approval at positions 2 and 3. The other four remain criteria_pass. The signal misses some unfinished clauses that end in ordinary words and does not detect factual contradictions; no claim of comprehensive semantic review is made.
- Release gate: 751 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning. Source diff reviewed. Live model-driven correction and browser presentation of this diagnostic remain unverified. No new model calls, private publication, merge/release or issue closure.

### REV-001 preserve simultaneous blockers and probe real revision: 19 November 2026

- Fixed timing-check aggregation overwriting an existing suspected_body_cutoff blocker. Reviews now retain both findings when the same draft has a cutoff signal and a duration overrun. Extended the application regression to exercise this combined case through blocked export and corrected revision while preserving the parent record.
- Replayed the actual synthetic attribute-selection author/reviewer outputs from the prior local scale run into a fresh isolated app mission. The cutoff safeguard correctly rejected the false PASS. Attempting the normal revision endpoint returned HTTP 400 because complete revision feedback exceeded its context allowance. No live inference started; the planned two local correction calls did not occur. The source runtime was read-only and unchanged.
- This is a newly reproduced practical revision limitation, not evidence that model-driven correction works. The guard correctly refused to omit feedback. Follow-up must address context-efficient revision feedback without dropping evidence or weakening the budget; browser disclosure remains unverified. No user intervention is required for that investigation.
- Release gate: 752 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning. Reviewed source diff. No model calls, private publication, merge/release or issue closure.

### REL-002 lossless revision assessment deduplication: 20 November 2026

- Revision feedback previously serialized the same criteria/reasons/quotations both inside raw review_output and inside the app assessment. It now references review_output.criteria only when parsed criteria and draft hash match exactly. Raw review output remains verbatim; app state, blockers, error details and all divergent findings remain present. Parent records are unchanged. Both planning and execution use the same stored feedback representation.
- Five regressions cover exact reconstruction, different findings, mismatched hashes, malformed JSON and duplicate keys. The application revision regression confirms the reference and cutoff diagnostic reach the author. Release gate: 757 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning.
- Repeated the previously blocked isolated revision using retained synthetic attribute-selection outputs. Preflight now accepted it, but the one local Qwen author call exhausted its 2,850-character escaped handoff allowance during the third slide. The app retained partial output, marked failed and did not run the reviewer. Parent stayed unchanged and acceptance remained not_assessed. This improves feedback representation but does not resolve practical revision capacity.
- Next work must address revision-stage context allocation or narrower explicit correction scope while preserving evidence. No claim of completed correction, browser validation or final acceptance. One local call, no paid calls, private runtime publication, merge/release or issue closure.

### REL-002 plan revision capacity per execution stage: 20 November 2026

- Revision planning previously charged the reviewer for author-only JSON examples, drafting guidance and the revision command. It now budgets against a separate reviewer prompt matching those execution-stage differences while preserving all references, feedback, optional-memory reserve and existing app-check headroom. Author input is still independently checked against the same context limit. Ordinary callers retain the prior planner behavior.
- Boundary regression verifies the larger draft still fits the actual reviewer context with escaped text and the full memory reserve; an oversized-author regression confirms a short reviewer prompt cannot bypass author validation. Release gate: 759 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning.
- The same isolated retained-content revision now received 4,947 escaped characters instead of 2,850. Both real local Qwen/Granite calls completed without output exhaustion. However the author returned the exact previous draft unchanged. Independent byte comparison and reading confirmed the cutoffs persisted; the app correctly marked the child completed_with_issues / needs_revision despite model PASS. Parent stayed unchanged and acceptance remained not_assessed.
- This repairs the tested capacity shortfall, not revision effectiveness. Follow-up should address the author's failure to act on recorded findings, along with semantic-review and browser validation limitations. Two local calls, no paid calls, private publication, merge/release or issue closure.

### REV-001 explicit cutoff repair instruction: 20 November 2026

- Revision instructions now distinguish application blockers from prior model PASS. For the app's suspected_body_cutoff diagnostic, the author is explicitly asked to rewrite affected bodies as complete shorter thoughts, preserve IDs/timings/evidence, and avoid copying clipped text or merely appending punctuation. Planning and execution share the helper; raw model text cannot activate the targeted instruction.
- Added a diagnostic-source regression and extended the application revision assertions. Release gate: 760 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning. Source diff reviewed.
- Retested the same isolated synthetic parent with two real local Qwen/Granite calls. The child completed with passing timing/layout and structured review; independent inspection confirmed complete revised bodies of 405, 415 and 419 characters. Slide IDs, timings and speaker notes were preserved, and the original parent remained unchanged. Acceptance stayed not_assessed. This is one successful targeted repair sample, not reliable correction across all cases.
- The bodies remain close to the panel ceiling despite the shorter-drafting request. The claim that a verifier cannot redistribute attributes still conflicts with the notes' post-disclosure limitation, and broad refusal/no-data language remains. Semantic review, broader correction tests, browser disclosure and final rendering remain open. No paid calls, private publication, merge/release or issue closure.

### REV-001 contrast supporting and contradictory evidence: 20 November 2026

- Reviewer guidance now explicitly checks supporting and contradicting passages, including speaker notes, and distinguishes quotation presence from criterion satisfaction. It compares the same actor/action/stage so a limitation on later use is not automatically inconsistent with controls on initial disclosure. This is model guidance, not a deterministic semantic validator.
- Added a regression covering reviewer-only guidance and unchanged author/no-criteria behavior. Release gate: 761 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning.
- Controlled isolated app tests replayed the real synthetic revised outline to a local Granite reviewer against an explicit redistribution-consistency criterion. The contradictory version was correctly rejected with both conflicting passages quoted. An initial guidance version also falsely rejected a corrected control; the final stage/scope distinction then correctly rejected the contradictory version and passed the corrected control. Independent inspection confirms that specific contrast. Four local reviewer calls total; author output was controlled, not newly generated.
- The corrected control changes only the redistribution claim; it does not establish other claims or overall presentation readiness. Both final cases retained not_assessed user acceptance. Generalization across criteria, full multi-criterion generation/revision, refusal semantics, browser disclosure and rendering remain open. No paid calls, private runtime publication, merge/release or issue closure.

### REV-001 browser verification of cutoff and corrected child: 20 November 2026

- Opened the real application in Chrome against the isolated synthetic cutoff/revision database, using a temporary local server. The parent mission visibly showed unresolved issues, needs_revision, suspected_body_cutoff and the affected slide positions alongside the retained model PASS criteria and original output. It offered JSON export but no inspection PowerPoint or artifact-review controls.
- Opened the previously corrected child: the UI showed revision round/parent provenance, completed execution, passing layout/timing/review and explicit unassessed acceptance. Inspection-only PowerPoint and separate artifact-review controls were present. No export, model call, revision or acceptance action was triggered during this read-only navigation.
- This verifies browser disclosure of the two recorded states, not semantic correctness, new generation or the downloaded artifact. The child's known redistribution contradiction remains unresolved in that historical record. The normal user runtime was not touched; the temporary server was stopped afterward.
- Release check: 761 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning. Validation-only slice, no redundant regression. No model calls, private publication, merge/release or issue closure. Broader multi-criterion correction and final artifact validation remain open.

### UAT-001 fresh multi-criterion authoring and three-slide render: 20 November 2026

- Added an explicit body/notes consistency criterion to the durable local fixture, covering initial disclosure versus later verifier use and refusal signals versus identity attributes. Extended the payload/API-validation regression to preserve all four criteria. Release gate: 761 tests, three JavaScript checks and 80 source files pass; existing Starlette/httpx warning.
- Fresh isolated attribute-selection mission used two real local Qwen/Granite calls, not replayed author content. Three 100-second slides completed with four passing criteria and unassessed acceptance. Independent reading found complete bodies/notes, an explicit post-disclosure limitation, and refusal clearly distinguished from attribute transmission. This is a small fresh sample; the six-section run with the expanded criteria remains pending.
- Exported the inspection PowerPoint through the app and rendered the exact hash-verified bytes into three pages. Inspected all pages: no obvious clipping or overlap; flow diagrams and complete bodies were visible. Primary PDF extraction warned about unmapped glyphs/missing fragments, while independent extraction recovered every flagged fragment. Warning report remains intact, not relabeled clean.
- Diagram wording still warrants review: the first slide says the holder sets purpose/sends a request, while the surrounding workflow concerns a verifier request; the second diagram places purpose confirmation after attribute approval. These are not resolved by the body/notes-only criterion. Full diagram semantics, two-agent artifact review, researched comparison and actual personalization remain open. No paid calls, private publication, merge/release or acceptance closure.

### ART-002 include flow actors and ordering in generation/review: 21 November 2026

- Composed/section author guidance now requires flow labels to preserve actors and prerequisite order from the body/notes. Workflow reviewers are directed to inspect ordered flow_steps and captions, with no claim of visual validation. The durable local fixture adds a fifth criterion for verifier request, purpose review, approval and subsequent disclosure. Extended scope/payload regressions; release gate: 762 tests, three JavaScript checks and 80 source files pass, with the existing Starlette/httpx warning.
- Fresh three-slide local Qwen/Granite mission completed all five criteria. Independent reading confirmed the first diagram now has verifier request before holder purpose review/approval and disclosure. Bodies were complete and refusal distinguished from attributes. However the final slide still states purpose-only use while its notes disclaim secondary-use enforcement, and the flow label about retained control lacks the body's future-disclosure qualifier. Model PASS does not resolve those ambiguities.
- A separate negative control replayed the previously observed wrong-order diagram to one real Granite call with an explicit flow-order criterion. The reviewer incorrectly passed it, quoting body/notes rather than the contradictory ordered labels. Thus this change improves author guidance and test coverage but does not establish dependable diagram review. This false positive remains open; no new render or artifact acceptance is claimed.
- Three local calls total (two fresh author/reviewer, one reviewer control); acceptance stayed not_assessed. No paid calls, private publication, merge/release or issue closure. Next review work must directly address missing diagram evidence rather than infer diagram correctness from adjacent prose.

### REV-001 ordered flow evidence and branch controls: 21 November 2026

- Validated native outlines now expose a canonical JSON array of each flow's exact labels in original order as an evidence choice. Existing individual labels and prose remain available; retained drafts are unchanged. Reviewer guidance requests array quotations and distinguishes refusal/failure branches from successful approval/disclosure paths while still checking contradictions within each branch.
- Two regression cases verify exact ordered-array evidence across whitespace, escaped quotes and Unicode, and reject a reversed array not present in the draft. Extended reviewer-guidance coverage. Release gate: 764 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx deprecation warning remains. Source diff reviewed.
- Earlier controls with array evidence but without branch guidance rejected the incorrect diagram, then incorrectly rejected a corrected diagram because its refusal branch did not perform approval/disclosure. With the final branch guidance, one real local Granite call passed the corrected control and quoted both actual ordered arrays. A second call nevertheless falsely passed the incorrect diagram, quoting only adjacent prose. Therefore the final paired controls do NOT establish reliable flow review; the negative case remains unresolved. These were controlled retained synthetic authors, not fresh generation.
- This run made two completed local reviewer calls; an initial sandbox connection failure made no successful inference. The preceding unfinished slice made two reviewer calls. Acceptance remained not_assessed. No new render, full-deck validation or artifact acceptance is claimed. Next work should address enforcement of criterion-relevant ordered evidence and the incorrect actor/order finding rather than continue treating prompt-only PASS as dependable.
- No paid calls, runtime publication, merge, release or issue closure. Full five-criterion scale testing, final artifact review, researched comparison and actual personalization remain open.

### REV-001 explicit native flow evidence coverage: 23 November 2026

- Added the opt-in criterion prefix `Native flow evidence: ` followed by a review requirement. A passing native-outline assessment must quote every distinct nonempty ordered flow array in that criterion's own evidence; prose, partial coverage and evidence under a different criterion cannot substitute. Malformed reserved prefixes reject at admission and retained-review validation. Existing unprefixed criteria are unchanged.
- The composer explains this native-draft-only contract, and the local scale fixture opts into it. Coverage is limited by the existing eight-quotation review schema: no flows or more than eight distinct flows cannot receive a passing coverage assessment. Rendered artifact review remains a separate assessment and does not apply this native-array guard. Exact quotation and semantic correctness remain different claims; a fully quoted wrong verdict is still possible.
- Sixteen added regression cases cover complete/partial/reordered/prose evidence, duplicate flows, missing or invalid outlines, fail/unknown preservation, criterion isolation, unprefixed/artifact compatibility and malformed prefixes. An isolated application integration verifies a prose-only false PASS remains completed_with_issues, blocks inspection export, and permits a fully evidenced child revision without changing the parent or granting acceptance.
- Two real local Granite reviewer calls used controlled retained synthetic authors. The incorrect control now failed, quoting all three actual ordered arrays and identifying the missing verifier-initiated request/purpose step. The corrected control passed with all ordered arrays quoted, including its separate refusal branch. Independent comparison confirms this paired outcome; it is one targeted test, not proof of general semantic reliability or fresh full-deck generation. Both acceptance states stayed not_assessed.
- Release gate: 780 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx deprecation warning remains. Source diff reviewed. No paid calls, private runtime publication, merge/release or issue closure.
- Next: fresh full five-criterion scale validation with this explicit evidence contract, then final artifact validation. Updated composer-help browser validation, broader adversarial review, researched comparison and actual personalization remain open.

### UAT-001 full scale with enforced flow evidence: 23 November 2026

- Ran the durable isolated local Qwen/Granite workflow with all five criteria, including the new native-flow evidence contract. All twelve author/reviewer calls completed. Independently parsed six sections of three 100-second slides, zero discussion, eighteen slides and 1,800 declared seconds. Every flow criterion quoted all distinct arrays in its own section. All model criteria and app layout/timing checks passed; acceptance remained not_assessed.
- Independently read all eighteen bodies, notes and flows. Bodies are complete and 213–322 characters, below panel ceilings. Content acceptance still fails: the explicit-approval section says no data is sent on refusal, while its next slide describes transmitting a refusal signal. The audit section claims consent binding prevents later misuse, despite the sharing section admitting post-disclosure revocation relies on unenforceable verifier compliance. Several diagrams imply guaranteed control over verifier use or deletion, although notes qualify it. Reviewers missed these distinctions despite full flow evidence coverage. The evidence guard works, but does not establish semantic reliability.
- Exported the inspection PowerPoint through the application endpoint and rendered the hash-verified bytes (SHA-256 c61ae6086564d01146c7f5f7a4588a18bbb01b35606306f858c48d2485cb0c45). Inspected all eighteen rendered pages via three six-page contact sheets: titles, bodies, flow labels and footers are visible with no obvious clipping or overlap. This is a standard-layout synthetic deck, not customer-template or picture relevance validation.
- Primary PDF extraction retained needs_review warnings; the independent extractor recovered every flagged fragment, with none missing in both. The original report remains unchanged. This does not promote the artifact to accepted or prove font fidelity. No dual artifact review or final accepted export was requested for content known to be unresolved.
- Release gate rerun: 780 tests, three JavaScript checks and 80 allowlisted source files pass, with the existing Starlette/httpx warning. Validation-only slice; no production change or redundant regression added. Twelve local calls; no paid calls, runtime publication, merge/release or issue closure.
- Next work should target the concrete refusal-versus-signal and post-disclosure-control contradictions, including whole-deck consistency, rather than relax evidence checks. Updated composer-help browser verification, researched comparison and actual personalization remain open. No user intervention is required yet.

### REV-001 block reproduced native-outline contradictions: 23 November 2026

- Added a deliberately narrow application signal for paired explicit assertions: no data sent on holder refusal versus a transmitted refusal signal; absolute lifecycle/misuse control versus an explicit unenforceability limitation. When both patterns occur within one native outline, review stays needs_revision despite model PASS. Exact excerpts retain slide/field/character positions, raw model assessments remain intact, and simultaneous cutoff blockers are preserved. This is not general factual verification; paraphrases, negated/quoted examples and cross-section comparisons remain limitations requiring broader validation.
- Revision guidance distinguishes identity attributes from signaling and future wallet controls from post-disclosure guarantees. Original drafts and limitations remain available. Diagnostic excerpts avoid repeating whole paragraphs already present in revision context. Compact-JSON and concise-note guidance preserves existing hard output/context guards rather than raising limits.
- Four regressions cover both conflicting pairs, exact excerpt locations, qualified repairs, cross-slide pairs, absent counterparts and simultaneous cutoff diagnostics. Release gate: 784 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Replayed all six retained full-run reviews without modifying their source records: explicit approval and sharing/minimization now require revision, the other four retain their prior review result. This does not clear the known audit-versus-sharing cross-section contradiction.
- Isolated app revision of explicit approval completed two real local calls. Independent inspection confirmed the body now says no identity attributes while preserving refusal signaling, notes, IDs and timings; all five criteria passed, inspection export returned 200, and acceptance stayed not_assessed. Parent remained unchanged.
- Post-disclosure repair initially exhausted its 2,700-character escaped handoff allowance. Compact located diagnostics raised the allowance to 3,229 without changing the budget guard, but the next author still exhausted it. Refined compact-output guidance allowed author and reviewer to finish; however the author retained an absolute lifecycle-control claim and the model again passed it. The app correctly kept needs_revision and blocked inspection export (409). Parent remained unchanged. Six real local calls total across these controlled tests; no accepted artifact or complete content fix is claimed.
- Remaining: reliable post-disclosure repair, whole-deck consistency, broader semantic coverage, updated diagnostic UI validation, researched comparison and actual personalization. No paid calls, private runtime publication, merge/release or issue closure.

### REV-001 avoid treating rebuttals as affirmative claims: 23 November 2026

- Adversarial regression checks found the new narrow contradiction signal wrongly blocked explicit rebuttals such as saying a no-data claim is false, instructions not to make that claim, and quoted examples labelled incorrect. All six negative controls failed before the fix. Claim matching now requires a directly asserted sentence rather than a phrase embedded inside those forms. Exact located excerpts and the original paired-evidence requirement remain intact.
- Added three positive controls for direct assertions after introductory text, including Unicode apostrophes and the later-misuse phrase. Character offsets still reproduce the exact native field substring. This deliberately narrows detection; it is not a full quotation/negation parser, and complex quotations, paraphrases or different scopes still require semantic review.
- Independently replayed the six retained full-run reviews: sections 3 and 4 remain needs_revision and the other four retain their prior verdicts. Rechecked the actual isolated application export endpoints: the previously corrected refusal child returns 200, while the still-contradictory post-disclosure child returns 409. Reads/download checks left both mission records unchanged and acceptance not_assessed. No new model calls or rendering were needed for this deterministic correction.
- Release gate: 793 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Nine new regression cases; source diff reviewed. No paid calls, private publication, merge/release or issue closure.
- Reliable post-disclosure correction, whole-deck consistency, broader semantic coverage, diagnostic UI validation, researched comparison and actual personalization remain open. This slice prevents a demonstrated false blocker without claiming that the outstanding content failure is repaired.

### REV-001 aggregate consistency across section boundaries: 23 November 2026

- Combined timed sections now recompute the narrow contradiction signals from every complete native author draft, even when each local reviewer passes. Findings map exact excerpts back to section, original slide, field and character offsets. A supported pair keeps the mission completed_with_issues; assembly rechecks current drafts and rejects a forged cached clean result. Missing, duplicate, partial or invalid section drafts cannot produce a clean aggregate signal.
- Recovery clears the prior aggregate check. Revision preflight recomputes paired findings and supplies them only to affected sections, explicitly marking other-section excerpts as evidence rather than instructions. Full drafts remain scoped to their own section. The author is instructed to revise only its own section while preserving supported limitations. These diagnostics count against the existing context budget; no guard is weakened.
- The console now displays a plain-language combined consistency result and paired locations/text using text nodes. Browser presentation of this new block remains unverified. A no_signal result means only that these narrow patterns did not fire; it does not establish semantic consistency, factual accuracy or acceptance.
- Six new regressions cover two/three-section false-PASS missions, blocked inspection/forged-cache rejection, corrected child revisions, untouched parents, omission of diagnostics from an unaffected third section, and missing/duplicate/partial/invalid author records. Release gate: 799 tests, three JavaScript checks and 80 allowlisted source files pass; final display-label edits also passed JavaScript syntax and diff checks. Existing Starlette/httpx warning remains.
- Independently replayed the real synthetic request/purpose and audit outputs from the previous eighteen-slide run through a fresh isolated application, without inference. Both original per-section reviews still pass, but the aggregate now catches the audit claim that consent prevents later misuse against the request section's explicit lack of post-disclosure enforcement. Status is completed_with_issues, inspection export returns 409 and acceptance remains not_assessed. The original runtime was read-only and unchanged.
- No new model calls, paid calls, private runtime publication, merge/release or issue closure. Real-model correction of these combined findings, reliable post-disclosure repair, broader semantic coverage, browser validation, researched comparison and actual personalization remain open.

### REV-001 share bounded repair guidance with aggregate-only findings: 24 November 2026

- A real local revision of the two-section cross-consistency fixture reproduced a capacity failure: the request/purpose author and reviewer completed, but the audit author exhausted its 2,644-character escaped handoff allowance. The fourth call did not run. The mission failed with retained partial output and acceptance not_assessed; parent remained unchanged.
- Inspection found that compact-JSON, concise-note and qualified post-disclosure repair guidance applied only to a local consistency blocker. A finding present solely in combined_section_consistency received only the shorter scope instruction. The shared repair guidance now applies to either source, while unrelated/empty feedback remains unchanged and section-local scope is still explicit. Added a regression for the aggregate-only and empty cases.
- Retested with a fresh isolated retained-content parent and the same local models. The first section completed with a revocation-request formulation replacing the monitoring claim while preserving the limitation on enforcing verifier use. The audit author used compact JSON but still exhausted the unchanged 2,644 allowance during the third slide. The app correctly retained failure/partial state and did not run its reviewer. This fixes a missing instruction path, not the practical revision-capacity limitation or complete contradiction repair.
- Six local calls total across the two attempts (three each); no paid calls. All parent records remained unchanged, and no accepted artifact/export was requested. Next capacity work should reduce duplicated feedback representation without dropping evidence or relaxing context guards; prompt-only shortening has not resolved this sample.
- Release gate: 800 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Reviewed source diff. No private runtime publication, merge/release or issue closure. Reliable combined correction, broader semantics, browser validation, researched comparison and actual personalization remain open.

### REL-002 lossless revision feedback compaction: 24 November 2026

- Valid review JSON now enters revision feedback as values instead of an escaped JSON string. Exactly repeated long evidence quotations share explicit quote IDs and an unchanged-text lookup table. Criterion order, repeated occurrences, reasons, verdicts and hashes remain recoverable. Invalid, duplicate-key and unsupported-schema reviews remain verbatim; the parent retains its original raw review and feedback records its SHA-256. Planning and execution use the same representation; context guards remain unchanged.
- Six regressions cover valid/invalid representations and exact reconstruction with whitespace, Unicode, escaping, ordering and repeated quotes. Existing application revision coverage also checks review values and raw-output hashes. Release gate: 806 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- The values-only intermediate attempt still exhausted the audit author's 2,825-character allowance. Sharing repeated quotations increased the final allowance to 3,287, versus the original 2,644. A fresh isolated two-section revision then completed all four real local calls; the audit author produced all three slides instead of stopping in the third. Independently reconstructed both stored review projections exactly and verified the parent remained unchanged.
- Content repair remains unresolved: both model reviewers passed, but the audit still asserts that consent prevents later misuse, against the first section's explicit lack of post-disclosure enforcement. Independent reading also found unsupported monitoring/detection claims. The combined app check kept completed_with_issues and needs_revision; inspection export returned 409 without changing the mission, and acceptance remains not_assessed. Completing generation is not semantic acceptance.
- No paid calls, runtime publication, merge/release or issue closure. Next work remains reliable correction of the identified claims, broader semantic coverage, diagnostic UI validation, researched comparison and actual personalization.

### REV-001 distinguish quoted claims from supported facts during repair: 24 November 2026

- Consistency repair guidance now explicitly distinguishes quotations of prior draft claims from approved facts. A post-disclosure finding receives a fixed, scoped correction: qualify the body itself, distinguish disclosure logging from later verifier use, avoid unsupported monitoring/detection guarantees, and align notes/flows. Only the known finding kind activates this correction; reference passage text is never interpolated as instructions. Other consistency findings retain refusal/attribute guidance without the unrelated post-disclosure directive.
- Two regressions exercise local and combined findings, unrelated/empty controls and adversarial passage text. Updated an existing combined-cutoff test for the revised wording while retaining both required repair paths. Release gate: 808 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Fresh isolated two-section app revision completed all four local model calls within unchanged 5,657/3,287 author allowances. Independent inspection found the request section now places the post-disclosure limitation in its body, replaces unsupported monitoring with disclosure logging/revocation request, and preserves the lack-of-enforcement limitation in notes. Six slides and 600 seconds remain intact; parent unchanged.
- The audit author's parsed content remained unchanged, including the false prevention-of-misuse claim. Both model reviewers still passed. The aggregate app signal correctly retained needs_revision / completed_with_issues and inspection export returned 409; acceptance remains not_assessed. This is a partial improvement to repair behavior, not a reliable correction of every flagged section. No artifact acceptance or rendered validation was claimed for the blocked draft.
- Four local calls, no paid calls, private publication, merge/release or issue closure. Reliable audit-section correction and the remaining semantic, browser, research and personalization validation remain open; no user intervention is required for the next independent slice.

### REV-001 independent revision reviewer context: 24 November 2026

- Revision reviewers previously received the previous draft and model PASS alongside the new draft. Review execution now preserves selected sources and the new author output, but replaces author-only revision feedback with labelled prior application findings. Original drafts, model verdicts and whole-artifact reviewer assessments remain available to the author and in stored provenance; they are not supplied as evidence to the independent reviewer. Paired cross-section excerpts and application blockers remain explicit historical findings, not a verdict on the new draft.
- Planning uses the same reviewer reference projection, while independently checking that complete author feedback fits. No context limit or output enforcement is relaxed. Two existing two/three-section revision integrations now assert reviewer isolation and the exact current draft. A new regression verifies preserved application findings, immutable feedback, increased review capacity and rejection of oversized author context. Release gate: 809 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains.
- Four real local calls completed in a fresh isolated two-section revision. Author allowances increased from 5,657/3,287 to 12,169/12,167 because the reviewer no longer reserves duplicate old drafts/reviews. The request section retained its qualified limitation, but the audit's parsed content remained unchanged. Independent comparison verified six slides/600 seconds and the unchanged parent. Both model reviewers still passed; removing prior verdicts did not establish semantic reliability in this sample.
- The aggregate app check still detects the unresolved cross-section claim and keeps completed_with_issues / needs_revision. Authenticated inspection export returned 409 without mutating the child; acceptance remains not_assessed. No rendering or final acceptance was claimed for this blocked content. Next work must address reliable correction or escalation of unchanged flagged author content, rather than assume more context or independent reviewer inputs solve it.
- No paid calls, private publication, merge/release or issue closure. Remaining browser, semantic, research and personalization validation stays open; no user action is required yet.

### REV-001 expose unchanged revision attempts: 24 November 2026

- Native outline revisions now record a comparison bound to both raw draft hashes. Complete valid outlines are compared using schema-normalized content, so JSON whitespace/key-order changes do not masquerade as a correction. Results are changed, unchanged or unverified; changed never implies successful repair or acceptance. No new acceptance bypass or automatic retry was added.
- The console has an explicit comparison message for each revised author step. Browser presentation remains unverified. Subsequent revision feedback retains the comparison, and unchanged attempts receive a fixed instruction to rewrite flagged content rather than reformat it. Parent drafts remain untouched.
- Five regressions cover formatting-only changes, body changes, note changes, incomplete output and invalid outlines. Existing two/three-section app integrations verify changed and unchanged section metadata without altering acceptance behavior. Release gate: 814 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Replayed the previous real local outputs through an isolated application: request section reports changed, audit reports unchanged, and the known combined contradiction still blocks inspection export with 409. Then ran a genuine second revision with four local calls. Both author outlines remained unchanged, both reviewers passed, and the new comparisons accurately report unchanged for both. The parent stayed identical and acceptance remains not_assessed.
- Independent reading confirms the audit still contains the unsupported prevention-of-misuse and monitoring claims. This slice makes failed correction attempts explicit; it does not solve their content. Further prompt-only retries on this same sample have not demonstrated benefit. Next work should evaluate a bounded targeted-edit repair path while retaining source evidence, content validation and all export guards. No paid calls, private publication, merge/release or issue closure.

### REV-001 bounded targeted repair after an unchanged native revision: 24 November 2026

- A hash-verified unchanged native outline with a post-disclosure consistency finding now uses targeted slide edits on the next permitted revision. Edits can replace body, notes and flow labels only. The app validates the base hash, unique existing slide IDs, schema and a real content change, applies edits atomically, then validates the complete outline through the existing timing/source/layout/consistency/reviewer path. Titles, IDs, timings, source claims and image fields are preserved. Both the raw edit response and applied outline remain retained. Invalid or oversized results fail without a reviewer call; no automatic retry or revision-limit bypass was added.
- Eleven regressions cover preserved structure/evidence, stale hashes, unknown/duplicate slides, unchanged edits, extra fields, invalid flows/JSON, mode eligibility and actual app success/failure paths. Reviewers receive the resulting outline, not the edit object. Release gate: 825 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- First local trial completed four calls but changed refusal wording rather than the flagged misuse claim; aggregate validation correctly remained blocked. Inspection identified unrelated refusal guidance in all consistency revisions. That guidance now activates only for a refusal finding, with regression coverage. Existing revision-count and duplicate-checkpoint guards rejected attempts to reuse consumed checkpoints; subsequent trials used fresh isolated replay fixtures without altering those guards.
- A second four-call local trial corrected the audit body/notes to say consent authorizes initial disclosure but does not prevent later misuse. The audit now logs disclosure rather than all later verifier use, and describes a revocation request without guaranteed deletion/cessation; its flow labels also changed. Independently read all six slides and notes, checked protected fields and parent immutability, and verified six slides/600 seconds. Both reviews passed and the narrow combined signal cleared. Acceptance remains not_assessed; this successful synthetic case does not establish general semantic reliability.
- Inspection export through the app returned 200. Rendered the hash-verified PowerPoint (SHA-256 a665fa6361a68a68e136f7cf1b9c3c8b4cefb6e97075e71b0a8e9b56d17d6deb) and visually inspected all six pages: bodies, flow boxes and footers are visible without obvious clipping/overlap. Primary PDF extraction still reports needs_review; the independent extractor recovered all flagged fragments, with none absent from both. The warning report is retained, not promoted to acceptance.
- Residual wording remains broader than proven support (for example, no-data-leakage language in notes and the abbreviated revocation flow label). Full eighteen-slide rerun, dual artifact review, browser diagnostics, researched comparison and personalization remain open. Eight local calls total, no paid calls, private publication, merge/release or issue closure.

### UAT-001 fresh full-scale validation and stricter summary: 25 November 2026

- Ran a fresh isolated six-section/eighteen-slide workflow through the app with twelve real local author/reviewer calls. All calls completed; independently parsed eighteen valid slides at 100 seconds each, zero discussion and 1,800 total seconds. No context/output exhaustion occurred. Every raw model criterion passed, but the application overrode explicit approval to needs_revision for the reproduced no-data/refusal-signal contradiction. Five section review states remain criteria_pass; combined consistency requires revision and the mission is completed_with_issues.
- Independently read all eighteen bodies, notes and flows. The run still contains unsupported monitoring and misuse-prevention claims. New phrasing also demonstrates the narrow detector's limits: the sharing section says revocation stops verifier use while admitting the holder cannot enforce it; request notes say purpose-bound usage rather than the detector's purpose-bound use; refusal recovery reopens a request that a later slide describes as terminal. These are unresolved semantic/wording issues, not validation successes. The previous six-slide targeted repair did not prevent new initial generation from repeating these claims.
- Verified authenticated inspection export returns 409 and leaves the mission unchanged. No export/render or artifact acceptance was attempted for this known-blocked deck. Acceptance remains not_assessed. Next semantic work should use these fresh variants as positive and negative regression cases and exercise repair at full scale; dual artifact review, browser diagnostics, research and personalization remain open.
- Hardened the durable scale runner summary: it now reports completed-call count, known review-state counts and combined-check state, and cannot pass a merely completed mission label with incomplete calls, missing/invalid reviews or unresolved combined findings. Only counts/known states are added, never generated text. Content/render quality remain explicitly not_assessed. Four new regressions and the existing scale test cover these misleading-summary cases. Current summary on the fresh run correctly reports twelve completed calls, five criteria_pass/one needs_revision, combined needs_revision and scale_checks_pass false.
- Release gate: 829 tests, three JavaScript syntax checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed. Twelve local calls, no paid calls, private runtime publication, merge/release or issue closure. No user intervention is needed for the next independent slice.

### REV-001 cover fresh revocation and usage variants: 25 November 2026

- Extended the narrow paired post-disclosure signal to the observed purpose-bound usage variant and the complete assertion that revocation stops verifier use paired with the explicit inability to enforce ignored revocation. The new claim must end as a sentence, avoiding the tested conditional suffixes; evidence still retains exact field offsets. This remains a conservative signal, not a general negation parser or factual verifier.
- Eight new regression cases cover both observed positives, raw model PASS preservation/application override, exact excerpt offsets, negation, conditional suffixes/prefixes and explicit quoted rebuttals. Release gate: 837 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Replayed all twelve retained real-model outputs from the fresh eighteen-slide run through a new isolated app without new inference. Sharing/minimization now requires revision in addition to explicit approval; four section review states remain criteria_pass and two require revision. The aggregate includes both refusal/data and post-disclosure findings, so the audit claim is now paired with the usage limitation across sections. Eighteen slides/1,800 seconds remain intact. Inspection export returns 409; the original source runtime and replayed mission remain unchanged.
- Negative control: rechecked the previously corrected six-slide targeted-repair mission. Its combined result remains no_signal and authenticated inspection export returns 200, without mutation or acceptance promotion. No re-render was needed for unchanged artifact content.
- No new model or paid calls, private publication, merge/release or issue closure. Full-scale repair is still required. Unsupported monitoring claims, recovery/terminal wording, broader semantic coverage, dual artifact review, browser diagnostics, research and personalization remain open. No user intervention is needed yet.

### UAT-001 full-scale first revision and reproducible bounded runner: 25 November 2026

- Ran the first revision of the isolated eighteen-slide replay through all twelve real local calls. All author/reviewer steps completed, all six review states are criteria_pass, and the narrow combined check is no_signal. Independently counted eighteen valid slides/1,800 seconds with zero discussion. The parent stayed unchanged; all six author comparisons report changed. Acceptance remains not_assessed.
- Independently read every revised body, note and flow. Request/purpose now disclaims monitoring/detection, explicit approval distinguishes refusal signals from attributes, sharing/minimization qualifies revocation as a request without guaranteed deletion/cessation, and audit disclaims prevention of later misuse and later-use monitoring. The previously detected claims are corrected at full scale in this sample.
- Content still needs work: explicit approval retains a broader claim that purpose binding prevents misuse for other purposes; refusal recovery reopens the same request later described as terminal; notes still contain broad no-data-leakage language and an unsupported ability to stop verifier use of a refusal log. Thus structural/model/app success is not independent content acceptance. Dual artifact review, remaining semantic correction, browser diagnostics, research and personalization remain open.
- Authenticated inspection export returned 200 (SHA-256 dde00e6cf5bac4352ad8d0bc7a04151f9951a71308de6dc92026b8814eae47f4), with parent and child unchanged. No new rendered or final artifact acceptance is claimed for content known to need correction.
- Extended the durable runner with explicit --revision-rounds 0/1/2, default zero. Each requested round can add up to twelve local calls; success or failure stops further revision attempts. It observes the exact returned child ID, verifies parent immutability and logs sanitized summaries. It does not bypass app revision limits or make paid calls. Reproducible command: `src/.venv/bin/python scripts/check_local_workflow.py --run-local --revision-rounds 2` (up to 36 local calls including initial generation).
- Four new regression cases cover parent-first listings, explicit limits, stopping on terminal success/failure, missing children and changed parents. Checked the new observation/stop helpers against the real completed child and parent without another model call. Release gate: 841 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed. Twelve local calls this run; no private publication, merge/release or issue closure.

### REL-002 lossless whole-artifact reference compaction: 25 November 2026

- Whole-artifact reviewers now receive a lossless representation that factors exact repeated sentence chunks and canonical application provenance. Paragraph order, whitespace, Unicode, repeated occurrences and original artifact/projection hashes remain intact. Noncanonical or duplicate-key metadata stays ordinary text. Small projections retain the original representation when encoding would increase size. Stored projections and exact-quotation validation are unchanged; no context guard is relaxed.
- Three regression cases cover independent reconstruction, malformed/noncanonical metadata, unchanged evidence, smaller-reference fallback and both integrity hashes. Release gate: 844 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Independently reconstructed all 252 paragraphs of the existing revised eighteen-slide artifact exactly. The encoded reference measures 19,173 characters versus 28,903 for the raw projection alone (the original escaped reference is larger). However, both complete reviewer contexts still exceed the 24,000-character guard even with no selected notes. This is a measured reduction, not a resolution of full-scale artifact review. No new model calls or acceptance promotion occurred.
- Next: reduce remaining representation/instruction overhead without losing evidence, then exercise both real local artifact reviewers. Remaining semantic contradictions, browser diagnostics, research and personalization validation remain open. No paid calls, private runtime publication, merge/release or issue closure; no user intervention required.

### REL-002 artifact-specific review instructions and full-scale execution: 25 November 2026

- Whole-artifact review now uses concise artifact-specific instructions, preserving the original task, all criteria, exact evidence/hash schema, conflicting-body/notes checks, branch scope and acceptance limitations. Native outline array-coverage instructions are excluded from this paragraph projection; native reviews and author prompts remain unchanged. No reference content or context guard is removed. A regression checks scope isolation and preservation of requirements.
- Release gate: 845 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- The previously blocked eighteen-slide artifact review now passes preflight and completed both real local reviewer calls through the app. Parent unchanged. First reviewer returned valid criteria_pass. Second returned invalid review_evidence: extra quotation marks, paraphrased punctuation and fabricated Body/Notes composites do not match the original paragraphs. The exact-evidence validator correctly rejected them; the attempt remains completed_with_issues, ordinary PowerPoint export returns 400, and acceptance remains not_assessed. No normalization or evidence bypass was applied.
- Both raw reviewers nevertheless asserted passing content, missing the independently observed purpose-binding/misuse and refusal/recovery contradictions. Successful execution resolves this fixture's input-capacity failure, not reliable semantic review or complete brief acceptance. Next work is artifact quotation reliability and remaining semantic findings; browser diagnostics, representative research and personalization stay open. Two local calls, no paid calls/private publication/merge/release/issue closure. No user intervention required.

### REV-001 artifact quotations exclude transport metadata: 30 November 2026

- New regressions exposed an artifact-review validation gap: a quotation absent from document paragraphs could pass by matching the serialized projection's added quotation marks, field names or artifact hash. Artifact reviews now match only original extracted paragraphs; ordinary retained-draft review keeps its existing raw-text behavior. No quotation is normalized, repaired or silently rewritten.
- Artifact reviewer instructions explicitly require one contiguous original-paragraph substring per quote, separate passages as separate items, and comparisons in reasons. They disallow added quote wrappers, labels, ellipses and changed punctuation. Eight regression cases cover literal text, wrappers, ellipses, cross-paragraph/composite quotations and transport metadata, including compatibility with ordinary drafts.
- A second real dual-local-review attempt on the eighteen-slide fixture passed preflight and completed both calls. Prompt guidance alone did not solve reliability: the first reviewer passed, while the second again produced invalid evidence (including changing an initial article). Both raw reviewers still claimed all criteria passed despite known semantic contradictions. Revalidated both retained outputs using the final stricter paragraph-only validator: same pass/invalid results. The parent remained unchanged, final export returned HTTP 400, and acceptance remains not_assessed. The live attempt began before the validator fix; final validation was independently replayed without additional inference or rewriting history.
- Release gate: 853 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed. Next work remains reliable evidence selection and semantic correction, then outstanding browser, research and personalization validation. Two local calls; no paid calls, private publication, merge/release or issue closure. No user action required.

### REV-001 bounded whole-artifact literal quotation grammar: 30 November 2026

- Whole-artifact local review now permits a larger explicit quotation grammar: all unique nonblank original paragraphs, at most 600 choices, 32,000 content characters and 48,000 serialized characters, with each quote still at most 2,000 characters. Individual draft limits remain 6,000. Oversized sets fall back as a whole to existing strict post-validation; no paragraph sampling or evidence truncation. Verdicts remain pass/fail/unknown and exact paragraph validation is unchanged. This bounds grammar transport separately from the unchanged 24,000-character model input guard.
- Five regressions cover full literal choices, duplicates, Unicode/quotes/whitespace, unchanged ordinary-draft limits and each whole-artifact size/count/serialization fallback. Release gate: 858 tests, three JavaScript syntax checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Third bounded review attempt on the same eighteen-slide artifact completed both real local calls. Grammar contained all 141 unique nonblank paragraphs (22,438 content characters). Both reviews now validate as criteria_pass; independently verified all 24 returned quotations are exact original paragraphs. Outputs were 6,091 and 5,431 characters, within the unchanged output limit. Parent unchanged; export returned HTTP 200 with exactly the original artifact SHA-256. Acceptance remains not_assessed. This resolves the reproduced quotation-mutation failure in this run without changing the artifact or normalizing model output.
- Both reviewers still incorrectly assert semantic consistency. The exact unchanged artifact retains the misuse-prevention claim, reopen/terminal contradiction and broad no-data-leakage wording already independently identified. Successful quotation selection and export are not content acceptance. This lineage has now used its three permitted artifact-review attempts; no limit was reset or bypassed. Next work must address semantic findings and use a legitimately revised artifact for further review, then complete outstanding browser, research and personalization validation. Two local calls; no paid calls, private publication, merge/release or issue closure. No user intervention required.

### REV-001 purpose-binding misuse contradiction signal: 30 November 2026

- Extended the narrow paired post-disclosure check to the reproduced direct assertion that purpose binding prevents misuse for other purposes, paired with the explicit limitation that the model does not address verifier enforcement after receipt. Complete-sentence boundaries and asserted-sentence checks exclude the tested negations, conditionals, quoted rebuttals and instructions. This is a conservative observed-pattern signal, not general semantic understanding.
- Six new regression cases verify exact evidence offsets, model PASS preservation with application needs_revision override, and qualified/rebutted negative controls. Release gate: 864 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Independently rechecked the unchanged eighteen-slide first revision: section 3 now has post_disclosure_control and the combined result is needs_revision. Authenticated inspection and previously passing artifact-review export both return HTTP 409 under fresh validation; mission records and raw model passes remain unchanged. The corrected six-slide artifact remains no_signal as a negative control. No new inference was needed to reproduce or verify the detection/export boundary.
- The content itself is not yet repaired. Historical completed status remains immutable; the existing ordinary revision endpoint only admits completed_with_issues, so a supported path to revise newly detected findings in formerly completed missions is the next implementation step. The reopen/terminal wording, broad no-data-leakage claims and broader semantic coverage also remain unresolved, alongside browser, research and personalization validation. No paid/model calls, private publication, merge/release or issue closure; no user intervention required.

### REV-001 recheck historically completed sections before revision: 1 December 2026

- Explicit revision now admits a historically completed section mission only when fresh consistency validation finds actionable paired contradictions. Saved PASS/finding fields do not decide admission; the original mission stays unchanged. Existing complete-pair, source/memory/agent revalidation, consent, duplicate-child, two-revision and three-recovery guards remain. The console exposes a capability-gated Recheck consistency and revise sections action with an explanation before the existing confirmation. Browser interaction for this new control remains unverified.
- Expanded two/three-section API regressions cover stale historical PASS, scoped corrective feedback, immutable parents, successful corrected child, and rejection without extra calls for clean children or already-used parents. Release gate: 866 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Ran the actual second revision of the eighteen-slide fixture through twelve local calls. All completed with six criteria_pass reviews and combined no_signal. Independently read all eighteen bodies/notes/flows: the newly flagged section now explicitly states consent does not prevent later misuse, limits audit scope and disclaims guaranteed deletion/cessation. Eighteen slides/1,800 seconds remain; parent unchanged. Inspection returned HTTP 200; a third revision request returned HTTP 409. Acceptance remains not_assessed.
- Other content remains unresolved: refusal recovery still reopens the same request that later text calls terminal, and broad no-data-leakage claims plus unsupported control over refusal-log use remain. No full-content or rendered acceptance is claimed. This lineage has used both revisions; no counters were reset. Next work remains these semantic gaps and legitimate follow-up validation, browser diagnostics, representative research and personalization. Twelve local calls, no paid calls/private publication/merge/release/issue closure; no user intervention required.

### REV-001 refusal terminal/recovery contradiction signal: 1 December 2026

- Added a narrow paired signal for directly asserting both that refusal is terminal for a specific request and that recovery re-evaluates the same request. Both sides require asserted sentence boundaries; tested new-request wording, negation, conditions and quoted rebuttals remain clear. Scoped revision guidance asks for one consistent lifecycle, distinguishes a new request/fresh consent when refusal is terminal, and preserves refusal non-disclosure without inventing evidence. This detects the reproduced wording, not arbitrary lifecycle contradictions.
- Five regressions cover positive/negative pairs, exact excerpt offsets, preserved raw model PASS with application needs_revision, and scoped repair guidance. Release gate: 871 tests, three JavaScript checks and 80 allowlisted files pass; the final strengthened PASS-override assertion also passed its focused five-case run. Existing Starlette/httpx warning remains. Source diff reviewed.
- Independently revalidated the unchanged full-scale second revision: combined needs_revision now identifies section 5 with refusal_terminal_recovery. Authenticated inspection returns HTTP 409; a further revision still returns HTTP 409 because the two-round limit is exhausted. All stored missions remain unchanged. No inference or counter reset was used. The older six-slide scratch fixture was unavailable in this run, so no new claim is made about rechecking it.
- The lifecycle content has not yet been repaired. Next validation needs a fresh legitimate mission with explicit lifecycle requirements and the new checks; broad leakage and refusal-log-control claims, wider semantic coverage, browser diagnostics, research and personalization remain open. No paid/model calls, private publication, merge/release or issue closure; no user action required.

### UAT-001 fresh explicit-lifecycle full-scale scenario: 1 December 2026

- The durable local workflow fixture now specifies its fictional lifecycle and limits explicitly: refusal permanently closes the original request; reconsideration uses a new identifier, renewed purpose review and fresh consent; no attribute disclosure does not imply no metadata leakage; later use and refusal logs cannot be forcibly controlled. These are synthetic scenario requirements, not claims about real wallet deployments. Production author/reviewer policy and validators are unchanged.
- Added a regression verifying that the complete requirement survives API validation and both author/reviewer prompts while retaining eighteen slides/1,800 seconds. Release gate: 872 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Ran a fresh isolated initial mission with twelve real local calls using the existing runner, with no automatic revisions. All calls completed; six criteria_pass reviews, eighteen valid slides/1,800 seconds and combined no_signal. Independently read all bodies, notes and flows. The previous same-request reopening and forced refusal-log control claims are replaced by new-request/fresh-consent and explicit non-enforcement limits; metadata leakage is acknowledged. Inspection returned HTTP 200 without mission mutation; acceptance remains not_assessed.
- Remaining independent findings: some notes say a lost refusal signal leaves the request pending while bodies describe permanent closure, without distinguishing local closure from the verifier's observation. The reconsideration slide assigns initiation to the holder, whereas the general flow/criterion assigns requests to the verifier. These require clarification/correction; model PASS does not resolve them. This run establishes that clearer scenario requirements improve the targeted content, not general semantic reliability. Whole-artifact review/rendering of this new artifact, browser diagnostics, representative research and personalization remain pending. Twelve local calls; no paid calls/private publication/merge/release/issue closure; no user action required.

### UAT-001 full-artifact and rendered validation of explicit lifecycle: 1 December 2026

- Both real local artifact reviewers completed against the fresh eighteen-slide explicit-lifecycle artifact with valid criteria_pass results. Final PowerPoint export returned HTTP 200 and exactly matched the retained inspection bytes. The parent and review records remained unchanged; acceptance is not_assessed.
- Rendered all eighteen slides and visually inspected all pages, with an additional full-resolution check of slide 15. Titles, bodies, flow boxes/arrows and footers show no obvious clipping or overlap. Primary PDF extraction remains needs_review; independent extraction found every flagged passage and reported no fragments missing in both. The original warning/report remains intact. This verifies this synthetic layout, not arbitrary customer templates, font fidelity or content correctness.
- Both reviewers again missed the known actor mismatch: slide 15 assigns new-request initiation to the holder while the review criterion specifies the verifier. They also gave unqualified consistency passes despite unresolved local-closure versus verifier-pending wording after refusal-message loss. Their exact quotations and valid schemas are not evidence that these semantic requirements pass. No automatic acceptance, content repair or claim of general review reliability is made.
- Release gate rerun: 872 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Validation-only slice, no redundant unit tests or production edits. Two local calls, no paid calls/private publication/merge/release/issue closure. Next implementation must address explicit actor/order enforcement and distinguish observer state before further acceptance; browser, representative research and personalization validation also remain open.

### REV-001 explicit forbidden native flow labels: 1 December 2026

- Added an opt-in timed-outline criterion, `Forbidden native flow label: Holder initiates new request`. It checks exact case-sensitive flow_steps labels across every slide, records offending slide positions, and rejects a model PASS when the specified label exists. A model fail/unknown remains unresolved even when the label is absent. Invalid criterion spellings and untimed scope reject; retained malformed criterion spellings fail closed. Artifact text review does not apply a native-array rule; assembly continues to revalidate native peer reviews.
- Prompt guidance and composer help explain the literal contract and warn against merely renaming a wrong actor. The reproducible scale scenario includes this additional explicit criterion. This does not infer actors from arbitrary prose, enforce general ordering, or catch paraphrases/case variants; semantic validation remains necessary.
- Seven new regression cases cover prohibited/allowed/case-variant labels, model failure preservation, malformed syntax and untimed scope. Release gate: 879 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Independently applied the explicit criterion to the retained real-model refusal/recovery outline with a synthetic PASS assessment: the validator rejects review_flow_label and identifies its third slide (whole-deck slide 15). No stored mission or criteria was changed, and this does not retroactively reject the prior mission under a criterion it did not request. New-criterion live generation and composer browser checks remain pending. No model/paid calls, private publication, merge/release or issue closure. Next work remains real enforcement-path validation, the local/verifier state ambiguity and broader browser/research/personalization checks; no user action required.

### REV-001 explicit-label API lifecycle and local observer-state trial: 1 December 2026

- Added an API regression covering the explicit forbidden-flow criterion from initial false model PASS through blocked inspection, forged saved-pass rejection, bounded corrected revision, unchanged parent and successful inspection with acceptance unassessed. Release gate: 880 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Ran a fresh isolated two-section/two-slide local scenario with the explicit label criterion and precise local-wallet closure versus verifier-notification semantics. All four calls completed. Both authors used verifier-led request labels and distinguished local closure from verifier awareness in prose, but the first body ended mid-clause. The existing cutoff check overrode model PASS and kept completed_with_issues.
- Independent inspection also found the second flow incorrectly chains granting consent into refusal closure/unaware-verifier states. The literal forbidden-label check correctly reports absence; that does not validate branch logic. The reviewer still falsely passed this sequence. This demonstrates the documented semantic limit rather than a general actor/order fix.
- One explicit revision completed four further local calls but returned both author outlines unchanged (hash-verified). The cutoff check still blocks inspection (HTTP 409); the parent remains unchanged and acceptance not_assessed. No output was repaired silently, no limits were relaxed and one revision remains. Next work should address unchanged cutoff repair and branch consistency, then complete outstanding browser/research/personalization validation. Eight local calls; no paid calls/private publication/merge/release/issue closure. No user action required.

### REL-001 bounded targeted repair after unchanged cutoff: 1 December 2026

- Extended hash-bound targeted native edits to an unchanged revision whose suspected_body_cutoff finding still reproduces from the exact retained draft. Stale cutoff findings, changed drafts and mismatched hashes do not activate this path. Existing atomic edit validation, protected fields, full composition checks and attempt limits remain unchanged.
- Four local calls exercised the remaining revision of the two-slide fixture. The first author now changed the unfinished body into complete text, preserving notes/flow and parent history, but length grew to 433 characters against the 420-character flow-panel ceiling. The existing compositor correctly retained section_layout / needs_revision despite model PASS. The second author remained unchanged with the known approval/refusal branch issue. This was partial repair, not successful completion; both revisions are now consumed.
- Fixed the newly observed repair-grammar gap: targeted body schema now uses a safe common ceiling from retained layouts (420 when any slide uses a flow/picture, otherwise 700). The compositor still validates each applied result, including changed layout choices; mixed-layout repairs deliberately use the smaller common budget. Independently verified that the retained overlong edit is rejected by the final grammar. No new live inference was run after this grammar addition, and no attempt limit was reset.
- Three new regressions cover unchanged/hash/cutoff activation, stale-finding exclusion, preserved timing and exact flow/plain body boundaries. Release gate: 883 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed. General branch semantics, final live repair validation, browser/research/personalization remain open. Four local calls, no paid calls/private publication/merge/release/issue closure; no user action required.

### REL-001 enforce targeted repair bounds independently of grammar: 2 December 2026

- Targeted repair application now rejects bodies exceeding the resulting slide's flow/picture/plain ceiling, single-step flows, and labels over 50 characters even if a provider ignores its schema. Validation remains atomic and preserves the original draft. The existing complete compositor check still handles other layout constraints. Six regression cases cover both body ceilings, label/flow cardinality and unchanged source on rejection.
- Release gate: 889 tests, three JavaScript checks and 80 allowlisted files pass; existing Starlette/httpx warning remains. Source diff reviewed.
- Ran one local Qwen provider-contract test on a new independent synthetic cutoff fixture, using the final repair schema/instructions. It returned an 89-character complete body distinguishing wallet-local closure from verifier notification. Hash-bound application passed, the cutoff signal cleared and the actual compositor produced a valid PowerPoint. This was a component-level local model check, not a new mission/reviewer/end-to-end acceptance run; no exhausted mission was cloned or reset and no stored history changed.
- This verifies bounded repair on the new fixture, not reliable correction of every prior mission. The earlier exhausted two-slide mission remains unresolved with its branch-logic issue. Whole-workflow validation, browser diagnostics, representative research and personalization remain pending. One local call, no paid calls/private publication/merge/release/issue closure; no user action required.

### REL-001 align repair grammar with newly added flows: 2 December 2026

- Inspection found a remaining schema/application mismatch: a plain retained slide permitted a 700-character repair body in the schema even when that edit added a flow, which application validation correctly rejected above 420 characters. The repair schema now distinguishes an empty flow from a two-to-five-step flow and applies the panel ceiling when a flow is added. A one-step flow is also excluded before application. Existing retained picture/mixed-layout ceilings and independent atomic application checks remain.
- Six regression cases cover zero, one, two, five and six labels plus the 420/421 boundary. Accepted cases pass schema validation, hash-bound application and actual PowerPoint composition; rejected cases fail both schema and application. Release gate: 895 tests, three JavaScript checks and 80 allowlisted source files pass, with the existing Starlette/httpx warning. Source diff reviewed and whitespace checks passed.
- This closes a deterministic contract mismatch, not the unresolved semantic branch defect. No live provider inference was performed for this schema change, so provider-specific grammar handling remains unverified. Earlier mission history and attempt limits were untouched. Broader workflow, browser, research and personalization validation remain open. No paid calls, private publication, merge/release or issue closure; no user action required.

### REL-001 live repair grammar branch compatibility: 2 December 2026

- A real local Qwen call against the preceding schema reproduced a provider compatibility failure: the returned edit contained only flow_steps, omitting required slide_id, body and speaker_notes. Standard JSON Schema validation rejected it. The observed output is consistent with selecting an anyOf branch without intersecting sibling requirements; unit schema validation alone had not established provider behavior.
- Made both layout branches self-contained, including required fields, allowed slide IDs, additional-field rejection and body/label bounds. The independent application checks remain unchanged. Added a regression validating each branch independently against incomplete edits, unknown IDs and protected-field injection.
- Repeated the same synthetic request once with the corrected schema. The local model returned a complete valid edit, preserved slide identity/timing, added the three requested refusal-path labels, and stated that the verifier may not receive the notification. Schema validation, hash-bound application and PowerPoint composition succeeded (33,716 bytes). This was a component contract check, not an app mission, rendered acceptance or proof of general semantic reliability. Two local calls total; no mission counters reset.
- Release gate: 896 tests, three JavaScript checks and 80 allowlisted source files pass; existing Starlette/httpx warning remains. Source diff reviewed. Earlier mission branch semantics and broader browser/research/personalization/end-to-end validation remain open. No paid calls, private publication, merge/release or issue closure; no user action required.
