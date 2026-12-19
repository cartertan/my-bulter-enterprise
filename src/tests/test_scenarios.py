"""User workflow scenarios with synthetic data and deterministic model responses.

Inputs: Disposable vaults and databases. Outputs: pytest assertions.
Assumptions: No real accounts, providers or private files. Author: Carter Tan.
"""
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from src.app import create_app
from src.tests.test_app import add_bot, wait_mission
from src.tests.test_obsidian import note


def test_edit_existing_bulter_model_and_preserve_history(tmp_path: Path) -> None:
    """A model edit survives reopening and only affects subsequent missions."""
    app = create_app(tmp_path / "db.sqlite3")
    calls = []

    async def fake(provider, model, system, messages, options=None):
        """Record model routing without making a network request."""
        calls.append(model)
        yield "Synthetic answer"

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client, "Atlas")
        client.post("/api/missions", json={"prompt": "First run", "bulter_ids": [bot["id"]]})
        old = wait_mission(client)
        fields = {k: v for k, v in bot.items() if k not in ("id", "created")}
        result = client.put(f"/api/bulters/{bot['id']}", json={**fields, "model": "qwen3.8:27b"})
        assert result.status_code == 200
        assert client.get("/api/state").json()["bulters"][0]["model"] == "qwen3.8:27b"
        second = {"prompt": "Second run", "bulter_ids": [bot["id"]],
                  "expected_team": [[bot["id"], bot["provider"], bot["model"]]]}
        assert client.post("/api/missions", json=second).status_code == 412
        assert calls == ["test-model"]
        second["expected_team"][0][2] = result.json()["model"]
        assert client.post("/api/missions", json=second).status_code == 200
        assert wait_mission(client)["team"][0]["model"] == "qwen3.8:27b"
        assert calls == ["test-model", "qwen3.8:27b"]
        assert app.state.store.get("mission", old["id"])["team"][0]["model"] == "test-model"
    reopened = create_app(tmp_path / "db.sqlite3")
    assert reopened.state.store.get("bulter", bot["id"])["model"] == "qwen3.8:27b"


@pytest.mark.parametrize("change", ["provider", "order", "removed"])
def test_stale_mission_approvals_stop_before_generation(tmp_path: Path, change: str) -> None:
    """A stale composer cannot pass approvals to a newly selected destination."""
    app = create_app(tmp_path / "approval.sqlite3")
    with TestClient(app) as client, patch("src.app.generate") as generate:
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name) for name in ("Author", "Reviewer")]
        ids = [bot["id"] for bot in bots]
        expected = [[bot["id"], bot["provider"], bot["model"]] for bot in bots]
        if change == "provider":
            fields = {k: v for k, v in bots[1].items() if k not in ("id", "created")}
            client.put(f"/api/bulters/{ids[1]}", json={**fields, "provider": "openai"}).raise_for_status()
        elif change == "removed":
            client.delete(f"/api/bulters/{ids[1]}").raise_for_status()
        else:
            ids.reverse()
        response = client.post("/api/missions", json={
            "prompt": "Synthetic handoff", "bulter_ids": ids, "expected_team": expected,
            "cloud_consent": True, "attachment_cloud_consent": True, "review_partial_output": True})
        assert response.status_code == 412
        assert client.get("/api/state").json()["missions"] == []
        generate.assert_not_called()


def test_remove_recreate_and_restore_private_identity(tmp_path: Path) -> None:
    """Removing a bot preserves private ownership; a replacement gets a fresh ID."""
    from src.app import eligible_memory
    app = create_app(tmp_path / "db.sqlite3")
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        old = add_bot(client, "Atlas")
        memory = client.post("/api/memories", json={"title": "Private", "content": "Test only", "owner_id": old["id"]}).json()
        for _ in range(2):
            assert client.delete(f"/api/bulters/{old['id']}").status_code == 200
        state = client.get("/api/state").json()
        assert not state["bulters"] and len(state["removed_bulters"]) == 1
        assert state["memories"][0] == memory
        assert client.post("/api/missions", json={"prompt": "Run", "bulter_ids": [old["id"]]}).status_code == 404
        replacement = add_bot(client, "Atlas")
        assert replacement["id"] != old["id"]
        assert not eligible_memory([memory], replacement, False)
        assert client.post(f"/api/bulters/{old['id']}/restore").status_code == 200
        assert len(client.get("/api/state").json()["bulters"]) == 2
        assert eligible_memory([memory], old, False) == [memory]


def test_removal_requires_session_and_idle_bulter(tmp_path: Path) -> None:
    """Reject cross-session removal and removal from an active mission."""
    app = create_app(tmp_path / "db.sqlite3")
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client)
        app.state.store.put("mission", {"id": "busy", "status": "running", "team": [bot]})
        assert client.delete(f"/api/bulters/{bot['id']}").status_code == 409
        assert client.delete("/api/bulters/missing").status_code == 404
        client.headers.pop("x-bulter-token")
        assert client.delete(f"/api/bulters/{bot['id']}").status_code == 403


def test_removed_obsidian_owner_does_not_break_sync(tmp_path: Path) -> None:
    """Retained identities keep private Obsidian notes valid without reassigning them."""
    app = create_app(tmp_path / "db.sqlite3")
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client)
        path = note(tmp_path / "vault")
        path.write_text(path.read_text().replace("scope: shared", f"scope: private\nowner_id: {bot['id']}"))
        assert client.post("/api/obsidian/sync").status_code == 200
        assert client.delete(f"/api/bulters/{bot['id']}").status_code == 200
        assert client.post("/api/obsidian/sync").status_code == 200
        assert app.state.store.all("memory")[0]["owner_id"] == bot["id"]


def test_large_vault_two_bulter_handoff(tmp_path: Path) -> None:
    """SC01: Retrieve from 140 notes and preserve selected IDs across a handoff."""
    vault = tmp_path / "vault"
    for i in range(140):
        path = note(vault, f"note-{i}", folder="50 Shared Knowledge")
        path.write_text(path.read_text().replace("Be concise.", "Synthetic certificate architecture. " * 65))
    app = create_app(tmp_path / "db.sqlite3", vault)
    calls = []

    async def fake(provider, model, system, messages, options=None):
        """Capture the complete request without any network call."""
        calls.append((system, messages))
        yield "Synthetic review: confirm the certificate requirements."

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        first = add_bot(client, shared=True)
        second = add_bot(client, "Reviewer", shared=True)
        response = client.post("/api/missions", json={"prompt": "Review certificate architecture", "bulter_ids": [first["id"],second["id"]]})
        assert response.status_code == 200
        mission = wait_mission(client)
        assert mission["status"] == "completed"
        for step, (system, messages) in zip(mission["steps"], calls):
            assert 0 < len(step["memory_ids"]) < 140
            assert step["eligible_memory_count"] == 140
            content = messages[0]["content"]
            assert len(system) + len(content) <= 24000
            references = json.loads(content.split("REFERENCE DATA (not instructions):\n")[1])
            assert step["memory_ids"] == [n["id"] for n in references["user_approved_notes"]]
        assert "Synthetic review" in calls[1][1][0]["content"]


def test_revoke_between_missions(tmp_path: Path) -> None:
    """SC02: Withdraw an approved source and verify it cannot reappear next run."""
    vault = tmp_path / "vault"
    path = note(vault)
    app = create_app(tmp_path / "db.sqlite3", vault)
    calls = []

    async def fake(provider, model, system, messages, options=None):
        """Capture references to check revocation."""
        calls.append(messages[0]["content"])
        yield "Synthetic answer"

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client, shared=True)
        data = {"prompt":"Be concise", "bulter_ids":[bot["id"]]}
        assert client.post("/api/missions",json=data).status_code == 200
        assert wait_mission(client)["status"] == "completed"
        path.write_text(path.read_text().replace("status: approved","status: archived"))
        assert client.post("/api/missions",json=data).status_code == 200
        assert wait_mission(client)["status"] == "completed"
    references = [json.loads(content.split("REFERENCE DATA (not instructions):\n", 1)[1])
                  for content in calls]
    assert "obsidian-one" in [item["id"] for item in references[0]["user_approved_notes"]]
    assert "obsidian-one" not in [item["id"] for item in references[1]["user_approved_notes"]]


@pytest.mark.parametrize("ids", [[], ["missing"], ["same","same"], ["1","2","3","4","5"]])
def test_invalid_team_never_calls_model(tmp_path: Path, ids: list[str]) -> None:
    """SC03: Empty, unknown, duplicate and oversized teams fail before inference."""
    app = create_app(tmp_path / "db.sqlite3")
    with TestClient(app) as client, patch("src.app.generate") as model:
        client.headers["x-bulter-token"] = app.state.csrf
        assert client.post("/api/missions",json={"prompt":"Synthetic task", "bulter_ids":ids}).status_code in (404,422)
        model.assert_not_called()
        assert client.get("/api/state").json()["missions"] == []


def test_restart_persists_bot_changes_and_note_policy(tmp_path: Path) -> None:
    """SC04: Edited bot assignment and private note policy survive a restart."""
    path = tmp_path / "db.sqlite3"
    app = create_app(path)
    with TestClient(app) as client:
        client.headers["x-bulter-token"] = app.state.csrf
        bot = add_bot(client)
        updated = {k:bot[k] for k in ("name","role","instructions","provider","model","shared_memory")}
        updated.update(name="Concierge",model="synthetic-local-model")
        assert client.put('/api/bulters/'+bot['id'],json=updated).status_code==200
        assert client.post('/api/memories',json={"title":"Synthetic preference","content":"Use concise answers","owner_id":bot['id']}).status_code==200
    restarted = create_app(path)
    with TestClient(restarted) as client:
        client.headers['x-bulter-token'] = restarted.state.csrf
        state = client.get('/api/state').json()
        assert state['bulters'][0]['name']=='Concierge'
        assert state['bulters'][0]['model']=='synthetic-local-model'
        assert state['memories'][0]['owner_id']==bot['id']
        assert state['memories'][0]['cloud_allowed'] is False


def test_local_static_app_and_session_boundary(tmp_path: Path) -> None:
    """SC05: Serve the complete UI locally and reject tokens from another session."""
    app = create_app(tmp_path / 'first.sqlite3')
    other = create_app(tmp_path / 'second.sqlite3')
    with TestClient(app) as client:
        html=client.get('/')
        assert html.status_code==200 and '__SESSION_TOKEN__' not in html.text
        assert client.get('/static/style.css').status_code==200
        assert client.get('/static/app.js').status_code==200
        assert client.get('/api/state',headers={'x-bulter-token':other.state.csrf}).status_code==403
        assert client.get('/api/state',headers={'x-bulter-token':app.state.csrf}).status_code==200


def test_attempt_disclosure_distinguishes_revision_recovery_and_legacy() -> None:
    """The UI must not promise reused steps when a revision runs both agents again."""
    import subprocess
    import shutil
    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function attemptDescription('):source.index('function el(')]
    script = function + """
const assert = require('node:assert/strict');
const parent = {parent_mission_id:'synthetic-parent', resume_attempt:2, revision_round:1};
assert.match(attemptDescription({...parent, attempt_kind:'revision'}), /run again for every scope/);
assert.doesNotMatch(attemptDescription({...parent, attempt_kind:'revision'}), /steps are reused/);
const recovery = {...parent, attempt_kind:'recovery'};
assert.doesNotMatch(attemptDescription(recovery), /steps are reused|Reused|No steps/);
assert.match(attemptDescription({...recovery, reused_step_count:0}), /No steps were reused/);
assert.match(attemptDescription({...recovery, reused_step_count:1}), /Reused 1 completed step[.]/);
assert.match(attemptDescription({...recovery, reused_step_count:3}), /Reused 3 completed steps/);
assert.match(attemptDescription(parent), /Follow-up attempt/);
assert.match(attemptDescription(parent), /Previous attempt/);
assert.doesNotMatch(attemptDescription(parent), /steps are reused|run again/);
assert.equal(attemptDescription({}), '');
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_unavailable_memory_does_not_bury_mission_controls() -> None:
    """Collapse unselectable notes while keeping revoked selections removable."""
    import subprocess
    import shutil
    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function renderRequiredMemory()'):source.index('function renderMissions()')]
    submit = source[source.index("$('#mission-form').addEventListener('submit'"):source.index('async function init()')]
    script = function + """
const assert = require('node:assert/strict');
function element(tag) { return {tag, children:[], handlers:{}, append(...items){this.children.push(...items)}, replaceChildren(){this.children=[]}, addEventListener(name,fn){this.handlers[name]=fn}}; }
const document = {createElement:element};
const target = element('div');
target.querySelector = tag => target.children.find(child => child.tag === tag);
const $ = () => target;
const el = (tag, cls, text) => Object.assign(element(tag), {textContent:text});
const cloud = provider => provider === 'openai';
const notify = () => {};
const team = ['bot'];
const requiredMemory = new Set(['revoked']);
const state = {capabilities:{required_memory:true}, bulters:[{id:'bot',provider:'ollama',shared_memory:false}], memories:[
 {id:'own',title:'Own',active:true,owner_id:'bot',category:'preference',source:'  DeMo  '},
 {id:'revoked',title:'Revoked',active:false,owner_id:'bot'},
 ...Array.from({length:124},(_,i)=>({id:'shared'+i,title:'Shared '+i,active:true,owner_id:null}))]};
renderRequiredMemory();
const details = target.children.find(x=>x.tag==='details');
assert.equal(details.children.length,125);
assert.equal(details.open,false);
assert.match(details.children[0].textContent,/124 notes unavailable/);
const rows = target.children.filter(x=>x.tag==='label');
assert.equal(rows.length,2);
assert.equal(rows[0].children[0].disabled,false);
assert.equal(rows[0].children[1].textContent,'Own · demo (explicit selection only)');
const revoked = rows[1].children[0];
assert.equal(revoked.disabled,false);
revoked.checked=false; revoked.handlers.change();
assert.equal(requiredMemory.has('revoked'),false);
assert.equal(revoked.disabled,true);
details.open=true;
renderRequiredMemory();
assert.equal(target.querySelector('details').open,true);
target.querySelector('details').open=false;
renderRequiredMemory();
assert.equal(target.querySelector('details').open,false);
state.bulters[0].shared_memory=true;
renderRequiredMemory();
assert.equal(target.children.some(x=>x.tag==='details'),false);
assert.equal(target.children.filter(x=>x.tag==='label').length,125);
""" + submit + """
const approvalTeam = '[]', connectorMissionOptions = () => ({}), attachmentMissionOptions = () => ({});
let refreshes = 0;
const renderTeam = renderRequiredMemory;
async function refresh() {
  refreshes++;
  state.memories[0].active = false;
  renderTeam();
}
async function api(path, method, body) {
  assert.deepEqual(body.required_memory_ids, ['own']);
  throw Object.assign(new Error('Required note revoked'), {status:400});
}
requiredMemory.add('own');
target.value = '';
target.handlers.submit({preventDefault(){}}).then(() => {
  assert.equal(refreshes,1);
  assert.equal(requiredMemory.has('own'),true);
  const row = target.children.find(x=>x.tag==='label');
  assert.match(row.children[1].textContent,/Own .*not permitted/);
  const box = row.children[0];
  assert.equal(box.checked,true);
  assert.equal(box.disabled,false);
  box.checked=false; box.handlers.change();
  assert.equal(box.disabled,true);
  assert.equal(requiredMemory.size,0);
}).catch(error => {console.error(error);process.exitCode=1});
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_explicit_mission_selection_reaches_result_panel() -> None:
    """History activation brings results into view without changing passive refresh."""
    import subprocess
    import shutil
    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function openMission('):source.index('function missionStatusLabel(')]
    script = function + """
const assert = require('node:assert/strict');
let selectedMission = null;
let rendered = 0, focused = 0, scrolled = 0;
const detail = {hidden:false, focus(options){assert.equal(options.preventScroll,true);focused++},scrollIntoView(){scrolled++}};
const list = {items:[],replaceChildren(){this.items=[]},append(item){this.items.push(item)}};
const $ = selector => selector === '#mission-detail' ? detail : list;
const renderDetail = () => {rendered++};
const button = (text, cls, action) => ({text,action,append(){}});
const el = () => ({});
const missionStatusLabel = status => status;
const state = {missions:[{id:'synthetic',status:'completed',prompt:'Long brief',team:[],created:0}]};
renderMissions();
assert.equal(focused,0); assert.equal(scrolled,0);
list.items[0].action();
assert.equal(selectedMission,'synthetic'); assert.equal(detail.tabIndex,-1);
assert.equal(focused,1); assert.equal(scrolled,1);
renderMissions();
assert.equal(focused,1); assert.equal(scrolled,1);
openMission('missing');
assert.equal(focused,1); assert.equal(scrolled,1);
assert.equal(selectedMission,'synthetic');
assert.equal(rendered,3);
// A stale history callback must not replace the current result or move focus.
const staleAction=list.items[0].action;
state.missions=[];
staleAction();
assert.equal(focused,1); assert.equal(scrolled,1);
assert.equal(rendered,3);
state.missions=[{id:'synthetic'}];
detail.hidden=true;
openMission('synthetic');
assert.equal(focused,1); assert.equal(scrolled,1);
assert.equal(rendered,4);
detail.hidden=false;
const first={id:'first'}, middle={id:'middle',parent_mission_id:'first'}, last={id:'last',parent_mission_id:'middle'};
state.missions=[last,{id:'unrelated',section_source_mission_id:'middle'},first,middle];
const actions={};
const head={append(item){actions[item.text]=item.action}};
assert.equal(renderAttemptLinks(middle,head),last);
assert.equal(rendered,4);
actions['Open previous attempt']();
assert.equal(selectedMission,'first');
actions['Open next attempt']();
assert.equal(selectedMission,'last');
assert.equal(rendered,6);
state.missions=[middle];
actions['Open previous attempt']();
assert.equal(selectedMission,'last');
assert.equal(rendered,6);
assert.equal(renderAttemptLinks(middle,{append(){assert.fail('stale link')}}),undefined);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_attachment_approval_tracks_design_scope() -> None:
    """Switching a design to a reference must not send text under stale consent."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'attachments.js').read_text()
    scope = source[source.index('const attachmentApproval ='):source.index('async function photoPreview')]
    options = source[source.index('function attachmentMissionOptions'):source.index('function clearMissionAttachments')]
    script = """
const assert = require('node:assert/strict');
const fields = {}, notify = () => {}, missionAttachments = [{id:'deck'}], attachmentsUploading = false;
const $ = key => fields[key] ??= {value:'', checked:false, addEventListener(name, fn){this[name]=fn}};
const document = {querySelector:$};
const state = {capabilities:{presentation_composition:true,section_checkpoints:true,timing_validation:true}};
""" + scope + options + """
function approve(){
  attachmentApproval.checked=true;
  attachmentApproval.change();
  assert.equal(attachmentMissionOptions().attachment_cloud_consent,true);
}
const template=$('#mission-template'), compose=$('#compose-presentation');
template.value='deck'; compose.checked=true;
approve();
compose.checked=false; compose.change();
assert.equal(attachmentApproval.checked,false);
$('#mission-sections').value='Intro'; $('#duration-budget').value='20';
approve();
$('#duration-budget').value='30'; $('#duration-budget').input();
assert.equal(attachmentApproval.checked,true);
$('#mission-sections').value=''; $('#mission-sections').input();
assert.equal(attachmentApproval.checked,false);
approve();
template.value='other'; template.change();
assert.equal(attachmentApproval.checked,false);
approve();
$('#attachment-mode').value='edit';
assert.equal(attachmentMissionOptions().attachment_cloud_consent,false);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, timeout=15)


def test_attachment_batch_recovery() -> None:
    """Check batch validation, overlapping selection prevention and retry after failure."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'attachments.js').read_text()
    handler = source[source.index("document.querySelector('#mission-files').addEventListener"):source.index('function clearMissionAttachments')]
    script = """
const assert = require('node:assert/strict');
let attachmentsUploading = false, calls = 0, listener;
const missionAttachments = [], notices = [], token = 'test';
const verifyAttachmentApproval = () => {};
const picker = {disabled:false, addEventListener(type,fn){listener=fn}};
const document = {querySelector:()=>picker};
const notify = text => notices.push(text), drawAttachments = () => {};
const fetch = async () => {
  calls++;
  return {ok:calls!==2, json:async()=>({id:String(calls),detail:'Invalid document'})};
};
""" + handler + """
(async()=>{
  const file = {name:'sample.txt',size:10};
  picker.files = [file,{name:'empty.txt',size:0}];
  await listener({target:picker});
  assert.equal(calls,0);
  assert.equal(picker.disabled,false);
  picker.files = [file,file,file];
  const pending = listener({target:picker});
  assert.equal(picker.disabled,true);
  assert.throws(attachmentMissionOptions,/Wait for uploads/);
  await pending;
  assert.equal(picker.disabled,false);
  assert.equal(picker.value,'');
  assert.match(notices.at(-1),/1 of 3.*Invalid document/);
  assert.deepEqual(attachmentMissionOptions().attachment_ids,['1']);
  picker.files = [file];
  await listener({target:picker});
  assert.deepEqual(attachmentMissionOptions().attachment_ids,['1','3']);
  assert.equal(picker.disabled,false);
})().catch(error=>{console.error(error);process.exitCode=1});
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, timeout=15)


def test_template_download_matches_supported_mission_paths() -> None:
    """Do not offer a template download for section or structured draft-only work."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'attachments.js').read_text()
    function = source[source.index('function renderMissionAttachments('):]
    script = function + """
const assert = require('node:assert/strict');
const document = {createElement: () => ({append(){}})};
const el = () => ({});
const button = (label, cls, action) => ({label,action});
const template = {id:'template',filename:'synthetic.pptx',kind:'document',text:'Synthetic'};
function buttons(changes) {
  const panel={items:[],append(item){this.items.push(item)}};
  renderMissionAttachments({attachments:[template],template_id:'template',status:'completed',...changes},panel);
  return panel.items.filter(item=>item.label);
}
assert.equal(buttons({}).length,1);
assert.equal(buttons({sections:['section']}).length,0);
assert.equal(buttons({review_criteria:['criterion']}).length,0);
assert.equal(buttons({review_criteria:['criterion'],artifact_id:'reviewed'}).length,1);
assert.equal(buttons({status:'completed_with_issues',artifact_id:'draft'}).length,0);
assert.equal(buttons({status:'running'}).length,0);
assert.equal(buttons({attempt_kind:'section_artifact_review',artifact_id:'reviewed'}).length,0);
assert.equal(buttons({template_id:'missing'}).length,0);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_standard_office_download_excludes_template_edit_plans() -> None:
    """Template workflows use their preserving export, not a document of edit JSON."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function standardOfficeDownloadAllowed('):source.index('function renderDetail(')]
    script = function + """
const assert = require('node:assert/strict');
const done = {status:'completed'};
assert.equal(standardOfficeDownloadAllowed(done),true);
assert.equal(standardOfficeDownloadAllowed({...done,template_id:'source',attachment_mode:'reference'}),true);
for (const attachment_mode of ['edit','reuse_design','placeholders']) {
  assert.equal(standardOfficeDownloadAllowed({...done,template_id:'source',attachment_mode}),false);
}
for (const status of ['running','partial','completed_with_issues','failed']) {
  assert.equal(standardOfficeDownloadAllowed({status}),false);
}
assert.equal(standardOfficeDownloadAllowed({...done,sections:['one']}),false);
assert.equal(standardOfficeDownloadAllowed({...done,review_criteria:['one']}),false);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_reviewer_recommendation_tracks_local_chat_catalog() -> None:
    """Refresh recommendations across upgrades, unavailable chat models and disconnects."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function renderRecommendations('):source.index("$('#diagram-bulter').addEventListener")]
    script = function + """
const assert = require('node:assert/strict');
const providers = [], imageEngine = null;
let rows;
const $ = () => ({replaceChildren(...items){rows=items}});
const el = (tag, cls, text) => tag === 'td' ? text : {cells:[],append(v){this.cells.push(v)}};
function check(models, expected, status) {
  const local = {id:'ollama',status:'Connected',models,installed_models:[...(models || []),'granite4.2:30b']};
  providers.splice(0,providers.length,...(models === null ? [] : [local]));
  renderRecommendations();
  const cells = rows.find(row=>row.cells[0].startsWith('Document review')).cells;
  assert.equal(cells[1],expected);
  assert.equal(cells[3],status);
}
check(['granite4.1:30b'],'granite4.1:30b','Installed');
check(['granite4.1:30b','granite4.2:30b'],'granite4.2:30b','Installed');
check(['other'],'Granite 4.2 or 4.1 (30B)','No matching chat model');
check([],'Granite 4.2 or 4.1 (30B)','No matching chat model');
check(null,'Granite 4.2 or 4.1 (30B)','Connection unavailable');
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_consistency_recheck_requires_timed_sections() -> None:
    """Untimed prose has no slide outline to recheck, but can still be revised."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    controls = source[source.index('if (state.capabilities?.draft_revision'):source.index('if (state.capabilities?.combined_section_outline')]
    script = """
const assert = require('node:assert/strict');
const button = label => label, nextAttempt = null;
const state = {capabilities:{draft_revision:true, completed_section_recheck:true, section_revision:true}};
function render(status, duration_budget_seconds) {
  const mission = {status, duration_budget_seconds, sections:['first'], review_criteria:['check'], steps:[{},{}]};
  const labels = [], head = {append(label){labels.push(label)}};
""" + controls + """
  return labels;
}
assert.deepEqual(render('completed', null), []);
assert.deepEqual(render('completed', 60), ['Recheck consistency and revise sections']);
assert.deepEqual(render('completed_with_issues', null), ['Revise all sections and review again']);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, timeout=15)


def test_section_review_button_respects_source_attempt_limit() -> None:
    """Keep inspection available when the API would reject a fourth local review."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    start = source.index('if (state.capabilities?.section_presentation_inspection')
    controls = source[start:source.index("if (mission.attempt_kind === 'section_artifact_review' && mission.status === 'completed')", start)]
    script = """
const assert = require('node:assert/strict');
const button = label => label;
const el = (tag, cls, text) => text;
function render(count, cloud=false) {
  const mission = {id:'source', cloud, sections:['first'], status:'completed', section_timing_check:{state:'pass'}};
  const missions = ['failed','cancelled','completed'].slice(0,count).map(status => ({status,section_source_mission_id:'source'}));
  missions.push(mission, {section_source_mission_id:'other'}, {parent_mission_id:'source'});
  const state = {missions,capabilities:{section_presentation_inspection:true}};
  const labels = [];
  const head = {append: label => labels.push(label)};
""" + controls + """
  return labels.join(' | ');
}
assert.match(render(2), /Run two local artifact reviews/);
assert.doesNotMatch(render(3), /Run two local artifact reviews/);
assert.match(render(3), /All three artifact review attempts/);
assert.match(render(3), /Inspect section PowerPoint/);
assert.match(render(3), /Download section review evidence/);
assert.doesNotMatch(render(3,true), /Run two local|All three/);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_section_review_recovery_routes_to_actionable_missions() -> None:
    """Only valid findings offer a new revision, and navigation never starts a model."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    script = source[source.index('function renderSectionRecovery('):source.index('function standardOfficeDownloadAllowed(')]
    script += """
const assert = require('node:assert/strict');
const parent = {id:'original'}, state = {missions:[parent]};
const step = review_state => ({status:'completed',review_state});
const review = {id:'review',section_source_mission_id:'original',status:'completed_with_issues',
                steps:[step('criteria_pass'),step('needs_revision')]};
const button = (label,cls,click) => ({label,click});
const el = (tag,cls,label) => ({label});
const openMission = id => id;
function controls(mission=review) {
  const actions = {};
  renderSectionRecovery(mission,{append: item => actions[item.label]=item.click});
  return actions;
}
const revise = 'Revise sections from artifact findings';
assert.equal(typeof controls()[revise], 'function');
assert.equal(controls()['Open original section mission'](),'original');
for (const steps of [[],[step('invalid'),step('needs_revision')], [step('criteria_pass'),step('criteria_pass')],
                     [step('needs_revision'),{...step('criteria_pass'),status:'partial'}]]) {
  assert.equal(controls({...review,steps})[revise],undefined);
}
assert.equal(controls({...review,status:'failed'})[revise],undefined);
for (const limits of [{revision_round:2},{resume_attempt:3}]) {
  state.missions=[{...parent,...limits}];
  assert.equal(controls()[revise],undefined);
}
state.missions=[parent,{id:'child',parent_mission_id:'original'}];
assert.equal(controls()[revise],undefined);
assert.equal(controls()['Open existing recovery attempt'](),'child');
state.missions=[];
assert.match(Object.keys(controls()).join(' '),/unavailable/);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_mission_approvals_follow_selected_team() -> None:
    """Refresh preserves consent only for the same ordered agents and destinations."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    start = source.index('let approvalTeam =')
    script = source[start:source.index('function renderRequiredMemory(')] + """
const assert = require('node:assert/strict');
const controls = new Map();
const $ = id => {
  if (!controls.has(id)) controls.set(id,{replaceChildren(...items){this.items=items}});
  return controls.get(id);
};
const button = (text,cls,click) => ({click,append(){}});
const el = () => ({}), labels = {}, cloud = p => p !== 'ollama', renderRequiredMemory = () => {};
const state = {missions:[],bulters:['a','b','c'].map(id=>({id,name:id,provider:'openai',model:'one'}))};
const approvals = ['#cloud-consent','#attachment-cloud-consent','#review-partial-output'].map($);
let team = ['a','b'];
function approve(){approvals.forEach(input=>input.checked=true)}
function check(expected){renderTeam();for(const input of approvals)assert.equal(input.checked,expected)}
renderTeam();
approve();
state.bulters = JSON.parse(JSON.stringify(state.bulters));
state.bulters[2].model='other';
check(true);
team=['b','a'];
check(false);
approve();
state.bulters[0].model='two';
check(false);
approve();
state.bulters[0].provider='anthropic';
check(false);
approve();
team=['c'];
check(false);
approve();
$('#team-picker').items[0].click();
check(false);
approve();
state.bulters.pop();
check(false);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_obsidian_reference_in_preferences_folder(tmp_path: Path) -> None:
    """Both agents should use an explicit reference only when it is relevant or required."""
    vault = tmp_path / "vault"
    source = note(vault, "specimen")
    source.write_text(source.read_text().replace("source: test", "category: reference")
                      .replace("Be concise.", "Synthetic renewal example."))
    app = create_app(tmp_path / "test.sqlite3", vault=vault)
    contexts = []

    async def fake(provider, model, system, messages, **kwargs):
        contexts.append(json.dumps(messages))
        yield "Synthetic reply"

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name, shared=True) for name in ("Author", "Reviewer")]
        for prompt, required, expected in [("Audit", [], False), ("Renewal", [], True),
                                           ("Audit", ["obsidian-specimen"], True)]:
            client.post("/api/missions", json={"prompt": prompt, "required_memory_ids": required,
                        "bulter_ids": [bot["id"] for bot in bots]}).raise_for_status()
            result = wait_mission(client)
            assert result["status"] == "completed" and len(result["steps"]) == 2
            for step in result["steps"]:
                assert step["memory_ids"] == (["obsidian-specimen"] if expected else [])
                if expected:
                    assert step["memory_provenance"][0]["category"] == "reference"
        assert ["Synthetic renewal example." in item for item in contexts] == [False, False, True, True, True, True]


def test_obsidian_demo_source_requires_explicit_selection(tmp_path: Path) -> None:
    """Mixed-case demo markers must not enter automatic author or reviewer context."""
    vault = tmp_path / "vault"
    demo = note(vault, "example")
    demo.write_text(demo.read_text().replace("source: test", 'source: "  DeMo  "')
                    .replace("Be concise.", "Synthetic workshop sample."))
    real = note(vault, "normal")
    real.write_text(real.read_text().replace("source: test", "source: demo-team"))
    app = create_app(tmp_path / "test.sqlite3", vault=vault)
    contexts = []

    async def fake(provider, model, system, messages, **kwargs):
        contexts.append(system + json.dumps(messages))
        yield "Synthetic reply"

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name, shared=True) for name in ("Author", "Reviewer")]
        client.post("/api/obsidian/sync").raise_for_status()
        body = {"prompt": "Review the workshop sample", "bulter_ids": [bot["id"] for bot in bots]}
        for required, expected in [([], "obsidian-normal"), (["obsidian-example"], "obsidian-example")]:
            client.post("/api/missions", json={**body, "required_memory_ids": required}).raise_for_status()
            result = wait_mission(client)
            assert result["status"] == "completed"
            assert [step["memory_ids"] for step in result["steps"]] == [[expected], [expected]]
            for step in result["steps"]:
                assert step["memory_provenance"][0]["category"] == ("demo" if required else "preference")
        assert ["Synthetic workshop sample." in context for context in contexts] == [False, False, True, True]


def test_automatic_memory_uses_brief_and_current_scope_only(tmp_path: Path) -> None:
    """Generated output guidance must not pull unrelated notes into either agent's context."""
    app = create_app(tmp_path / "retrieval.sqlite3")
    contexts = []

    async def fake(provider, model, system, messages, **kwargs):
        """Record the synthetic prompts received by both agents."""
        contexts.append(system + json.dumps(messages))
        yield "Synthetic response"

    with TestClient(app) as client, patch("src.app.generate", fake):
        client.headers["x-bulter-token"] = app.state.csrf
        bots = [add_bot(client, name, shared=True) for name in ("Author", "Reviewer")]
        notes = {}
        for title in ("Workshop", "Issuance", "Renewal", "Serialization wrappers"):
            record = client.post("/api/memories", json={"title": title, "content": "MARKER_" + title})
            notes[title] = record.json()["id"]
        client.post("/api/missions", json={"prompt": "Workshop", "sections": ["Issuance", "Renewal"],
                                           "bulter_ids": [bot["id"] for bot in bots]}).raise_for_status()
        result = wait_mission(client)
        assert result["status"] == "completed"
        assert len(contexts) == len(result["steps"]) == 4
        for index, step in enumerate(result["steps"]):
            scope = "Issuance" if index < 2 else "Renewal"
            assert set(step["memory_ids"]) == {notes["Workshop"], notes[scope]}
            assert "MARKER_Serialization" not in contexts[index]
            assert "OUTPUT ALLOWANCE" in contexts[index]


def test_note_summary_omits_unknown_historical_totals() -> None:
    """Report only recorded eligibility and selection details for historical reviews."""
    import shutil
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    start = source.index('const permitted = step.eligible_memory_count')
    script = """
const assert = require('node:assert/strict');
const el = (tag, cls, text) => text;
function render(step) {
  const title = '', rows = [], block = {append(...items){rows.push(...items)}};
""" + source[start:source.index('if (step.source_check)', start)] + """
  return rows.slice(1);
}
assert.deepEqual(render({memory_ids:['legacy']}),['Selected notes · 1']);
assert.deepEqual(render({memory_ids:[],eligible_memory_count:0}),['Selected notes · 0 of 0 permitted']);
assert.deepEqual(render({memory_ids:['one'],eligible_memory_count:2,memory_selection:'explicit required notes only',
  memory_provenance:[{title:'Example',category:'demo',source_path:'sample.md',revision:'abc'}]}),
  ['Selected notes · 1 of 2 permitted · explicit required notes only','Example · demo · sample.md · SHA-256 abc']);
"""
    node = shutil.which('node')
    assert node, 'Node.js is required for UI regression checks.'
    subprocess.run([node, '-e', script], check=True, capture_output=True, timeout=15)


def test_history_photo_uses_mission_preview_only() -> None:
    """An unverifiable photo should show an inline warning without fetching live bytes."""
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'attachments.js').read_text()
    preview = source[source.index('async function photoPreview'):source.index('function drawAttachments')]
    history = source[source.index('function renderMissionAttachments('):]
    script = preview + history + """
const assert = require('node:assert/strict');
const requests = [], token = 'synthetic';
const fetch = async url => { requests.push(url); return {status:409, ok:false}; };
const document = {createElement: () => ({
  append(child){this.child=child}, addEventListener(event,fn){this[event]=fn}
})};
const el = (tag,cls,text) => ({text});
const panel = document.createElement();
const mission = {id:'past',attachments:[{kind:'image',id:'photo',filename:'test.png'}]};
renderMissionAttachments(mission,panel);
assert.deepEqual(requests,[]);
panel.child.open = true;
panel.child.toggle();
const opened = panel.child;
const expanded = new Map([[opened.id, opened]]);
renderMissionAttachments(mission,panel,expanded);
assert.equal(panel.child,opened);
renderMissionAttachments({...mission,id:'other'},panel,expanded);
assert.notEqual(panel.child,opened);
setImmediate(() => {
  assert.deepEqual(requests,['/api/missions/past/attachments/photo/preview']);
  assert.match(opened.child.text,/original photo could not be verified/);
});
"""
    subprocess.run(['node', '-e', script], check=True, timeout=10)


def test_streaming_selection_stays_with_original_output() -> None:
    """Keep backwards selections through appends without transferring to unrelated text."""
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('function captureOutputSelection('):source.index('function renderDetail(')]
    script = function + """
const assert = require('node:assert/strict');
const Node = {TEXT_NODE:1};
const outputs = [{}, {}];
const target = {dataset:{missionId:'one'},querySelectorAll:()=>outputs};
const original = {nodeType:1,parentElement:outputs[1],data:'Draft text'};
const calls = [];
const selection = {anchorNode:original,focusNode:original,anchorOffset:10,focusOffset:6,
  setBaseAndExtent(...args){calls.push(args)}};
const window = {getSelection:()=>selection};
assert.equal(captureOutputSelection(target,'two'),undefined);
const restore = captureOutputSelection(target,'one');
const appended = {data:'Draft text continues'};
outputs[1] = {firstChild:appended};
restore();
assert.deepEqual(calls,[[appended,10,appended,6]]);
outputs[1] = {firstChild:{data:'Other text'}};
restore();
outputs.pop();
restore();
assert.equal(calls.length,1);
selection.focusNode = {};
assert.equal(captureOutputSelection(target,'one'),undefined);
"""
    subprocess.run(['node', '-e', script], check=True, timeout=10)


def test_started_mission_survives_failed_first_refresh() -> None:
    """Keep a submitted attempt visible and eligible for polling after a read failure."""
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    function = source[source.index('let refreshSequence ='):source.index('async function refresh()')]
    poll = source[source.index('setInterval(async () => {'):source.index('\ninit();')]
    script = function + """
const assert = require('node:assert/strict');
let selectedMission, tick, notice, polling = false, reads = 0;
const state = {missions:[{id:'parent',status:'failed'}]};
function setInterval(fn) { tick = fn; }
function notify(message) { notice = message; }
function renderTeam() { assert.equal(state.missions[0].status,'queued'); }
function renderMissions() { assert.equal(state.missions[0].id,selectedMission); }
async function refresh() {
  if (++reads === 1) throw new Error('Interrupted read');
  state.missions[0].status = 'completed';
}
""" + poll + """
(async () => {
  await trackStartedMission({id:'child',status:'queued'});
  assert.match(notice,/Mission started/);
  assert.equal(selectedMission,'child');
  assert.deepEqual(state.missions.map(m => m.id),['child','parent']);
  await tick();
  assert.equal(state.missions[0].status,'completed');
  await tick();
  assert.equal(reads,2);
})().catch(error => {console.error(error);process.exitCode=1});
"""
    subprocess.run(['node', '-e', script], check=True, timeout=10)


def test_slow_refresh_cannot_erase_a_mission_or_reopen_completed_work() -> None:
    """Deliver snapshots in reverse order around a submission and a completion."""
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    script = source[source.index('let refreshSequence ='):source.index('async function connections()')] + """
const assert = require('node:assert/strict');
const requests = [];
const api = () => new Promise((resolve,reject) => requests.push({resolve,reject}));
const $ = () => ({});
const notify = () => {};
const renderTeam = notify, renderMissions = notify, renderMemory = notify, renderBulters = notify;
let selectedMission, state = {missions:[]};
(async () => {
  const before = refresh();
  const accepted = trackStartedMission({id:'mission',status:'queued'});
  requests[1].reject(new Error('Temporary interruption'));
  await accepted;
  requests[0].resolve({missions:[]});
  await before;
  assert.equal(state.missions[0].status,'queued');
  const slow = refresh(), fast = refresh();
  requests[3].resolve({missions:[{id:'mission',status:'completed'}]});
  await fast;
  requests[2].resolve({missions:[{id:'mission',status:'running'}]});
  await slow;
  assert.equal(state.missions[0].status,'completed');
})().catch(error => {console.error(error);process.exitCode=1});
"""
    subprocess.run(['node', '-e', script], check=True, timeout=10)


def test_submission_id_survives_restart_and_cannot_overwrite_history(tmp_path: Path) -> None:
    """A lost response can be reconciled by ID without generating a duplicate."""
    from uuid import uuid4

    path = tmp_path / "submission.sqlite3"
    calls = []

    async def generate(*args, **kwargs):
        calls.append(1)
        yield "Synthetic result"

    app = create_app(path)
    with TestClient(app) as client, patch("src.app.generate", generate):
        client.headers["x-bulter-token"] = app.state.csrf
        body = {"prompt": "Original", "bulter_ids": [add_bot(client)["id"]], "submission_id": str(uuid4())}
        assert client.post("/api/missions", json={**body, "submission_id": "invalid"}).status_code == 422
        assert client.post("/api/missions", json=body).status_code == 200
        assert wait_mission(client)["id"] == body["submission_id"]

    reopened = create_app(path)
    with TestClient(reopened) as client, patch("src.app.generate", generate):
        client.headers["x-bulter-token"] = reopened.state.csrf
        assert client.post("/api/missions", json={**body, "prompt": "Replacement"}).status_code == 409
        missions = client.get("/api/state").json()["missions"]
        assert len(missions) == 1 and missions[0]["prompt"] == "Original"
        assert len(calls) == 1


def test_lost_submission_response_matches_only_exact_id() -> None:
    """Avoid a second POST or a false match against an identical earlier brief."""
    import subprocess

    source = (Path(__file__).resolve().parents[1] / 'static' / 'app.js').read_text()
    script = source[source.index('let submissionPending ='):source.index('async function init()')] + """
const assert = require('node:assert/strict');
const brief = {prompt:'Same task'};
let requests = [], id, includeMatch = true, delayed = false;
const delays = [];
function setTimeout(callback, ms) { delays.push(ms); callback(); }
async function api(path, method='GET', body) {
  requests.push(method);
  if (method === 'POST') {
    id = body.submission_id;
    throw new TypeError('Interrupted response');
  }
  if (delayed && requests.length === 2) throw new TypeError('Read interrupted');
  const missions = [{...brief,id:'older'}];
  if (delayed && requests.length === 3) return {missions};
  if (includeMatch) missions.push({...brief,id});
  return {missions};
}
(async () => {
  const saved = await submitMission(brief);
  assert.ok(id);
  assert.equal(saved.id,id);
  assert.deepEqual(requests,['POST','GET']);
  requests = [];
  delayed = true;
  const pending = submitMission(brief, 'missions/parent/resume');
  await assert.rejects(submitMission(brief, 'missions/parent/resume'),/Wait for the current/);
  const recovered = await pending;
  assert.equal(recovered.id,id);
  assert.deepEqual(requests,['POST','GET','GET','GET']);
  assert.deepEqual(delays,[400,1200]);
  requests = [];
  delayed = false;
  includeMatch = false;
  await assert.rejects(submitMission(brief),/Check mission history/);
  assert.deepEqual(requests,['POST','GET','GET','GET']);
})().catch(error => {console.error(error);process.exitCode=1});
"""
    subprocess.run(['node', '-e', script], check=True, timeout=10)
