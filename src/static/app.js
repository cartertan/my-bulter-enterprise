/* My Bulter Enterprise UI. Inputs: local API data. Outputs: safe DOM updates.
   Assumptions: one local user; no HTML rendering of model output. Author: Carter Tan. */
'use strict';
const $ = (selector) => document.querySelector(selector);
const token = $('meta[name="bulter-token"]').content;
let state = {bulters: [], memories: [], missions: []};
let providers = [];
let imageEngine = null;
let team = [];
let requiredMemory = new Set();
let filter = 'all';
let selectedMission = null;
let polling = false;
let timer;
const labels = {ollama: 'Ollama', lmstudio: 'LM Studio', openai: 'OpenAI', anthropic: 'Claude', openrouter: 'OpenRouter'};
const cloud = (p) => !['ollama', 'lmstudio'].includes(p);

function attemptDescription(mission) {
  if (!mission.parent_mission_id) return '';
  const source = `Previous attempt ${mission.parent_mission_id}.`;
  if (mission.attempt_kind === 'revision') return `Revision attempt ${mission.resume_attempt} · ${source} The author and reviewer run again for every scope; the prior attempt is preserved.`;
  if (mission.attempt_kind === 'recovery') {
    const count = mission.reused_step_count;
    const summary = !Number.isInteger(count) || count < 0 ? 'Step reuse was not recorded.'
      : count === 0 ? 'No steps were reused.'
      : `Reused ${count} completed step${count === 1 ? '' : 's'}.`;
    return `Recovery attempt ${mission.resume_attempt} · ${source} ${summary}`;
  }
  // Older saved attempts lack an explicit kind; do not infer whether steps were reused.
  return `Follow-up attempt ${mission.resume_attempt} · ${source} See the recorded steps for execution details.`;
}

function el(tag, className = '', text = '') {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}
function button(text, className, action) {
  const node = el('button', className, text);
  node.type = 'button';
  node.addEventListener('click', action);
  return node;
}
function notify(message) {
  $('#notice').textContent = message;
  $('#notice').hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => { $('#notice').hidden = true; }, 6500);
}
async function api(path, method = 'GET', body) {
  const response = await fetch(`/api/${path}`, {method, headers: {'Content-Type': 'application/json', 'X-Bulter-Token': token}, body: body ? JSON.stringify(body) : undefined});
  const result = await response.json();
  if (!response.ok) {
    const detail = typeof result.detail === 'string' ? result.detail : 'Please check the form fields and try again.';
    throw Object.assign(new Error(detail), {status: response.status});
  }
  return result;
}
function showView(name) {
  document.querySelectorAll('.view').forEach(v => {v.hidden = v.id !== `view-${name}`;});
  document.querySelectorAll('.nav').forEach(n => {
    n.classList.toggle('active', n.dataset.view === name);
    if (n.dataset.view === name) n.setAttribute('aria-current', 'page');
    else n.removeAttribute('aria-current');
  });
  $('#breadcrumb').textContent = {bulters: 'Bulters', missions: 'Missions', memory: 'Memory', models: 'Models & connections', connectors: 'Connectors'}[name];
  if (name === 'missions') renderTeam();
  if (name === 'connectors') refreshConnectors().catch(error => notify(error.message));
}
function selectedModel() {
  return $('#bulter-model').value === '__custom__' ? $('#bulter-custom-model').value.trim() : $('#bulter-model').value;
}
function modelEntryMode() {
  const custom = $('#bulter-model').value === '__custom__';
  $('#custom-model-row').hidden = !custom;
  $('#bulter-custom-model').required = custom;
  $('#bulter-custom-model').disabled = !custom;
}
function providerModels(model = selectedModel()) {
  const keepCustomEntry = arguments.length === 0 && $('#bulter-model').value === '__custom__';
  const id = $('#bulter-provider').value;
  const provider = providers.find(p => p.id === id);
  const models = [...new Set(provider?.models || [])];
  const choices = [{id: '', name: 'Choose a model'}, ...models.map(m => ({id: m, name: m}))];
  // Keep saved IDs available even when discovery is offline or the provider has no catalog.
  if (model && !models.includes(model)) choices.push({id: model, name: `${model} (saved or entered ID)`});
  choices.push({id: '__custom__', name: 'Enter a custom model ID…'});
  $('#bulter-model').replaceChildren(...choices.map(m => {const o = el('option', '', m.name); o.value = m.id; return o;}));
  $('#bulter-model').value = keepCustomEntry ? '__custom__' : model || (cloud(id) ? '__custom__' : '');
  modelEntryMode();
  $('#provider-help').textContent = cloud(id) ? 'Select a saved model or enter the exact provider model ID. Saving makes no paid request.' : `${provider?.status || 'Checking connections'}. All discovered chat models are listed. Saving changes future missions; no model downloads happen automatically.`;
}
function openBulter(bot = null, starter = null) {
  $('#bulter-form').reset();
  $('#bulter-form .form-error').textContent = '';
  $('#bulter-id').value = bot?.id || '';
  $('#bulter-name').value = bot?.name || starter?.name || '';
  $('#bulter-role').value = bot?.role || starter?.role || '';
  $('#bulter-instructions').value = bot?.instructions || starter?.instructions || 'Be helpful, precise and explicit about uncertainty. Ask when essential context is missing.';
  $('#bulter-provider').value = bot?.provider || 'ollama';
  $('#bulter-custom-model').value = '';
  $('#bulter-output').value = bot?.output_tokens || 4096;
  $('#bulter-context').value = bot?.context_tokens || 16384;
  $('#bulter-thinking').value = bot?.thinking || 'auto';
  $('#bulter-shared').checked = bot?.shared_memory || false;
  $('#bulter-dialog-title').textContent = bot ? 'Edit your Bulter' : 'Create a Bulter';
  providerModels(bot?.model || starter?.model || '');
  $('#bulter-dialog').showModal();
  connections();
}
function renderBulters() {
  $('#stat-bulters').textContent = state.bulters.length;
  $('#nav-count').textContent = state.bulters.length;
  $('#bulter-total').textContent = state.bulters.length;
  $('#stat-memory').textContent = state.memories.filter(m => m.active && !m.owner_id).length;
  $('#stat-missions').textContent = state.missions.filter(m => m.status === 'completed').length;
  const grid = $('#bulter-grid');
  grid.replaceChildren();
  const bots = state.bulters.filter(b => filter === 'all' || cloud(b.provider) === (filter === 'cloud'));
  for (const bot of bots) {
    const card = el('article', 'card');
    const top = el('div', 'card-top');
    const provider = providers.find(p => p.id === bot.provider);
    top.append(el('div', 'avatar', bot.name[0].toUpperCase()), el('span', `badge ${cloud(bot.provider) ? 'cloud' : provider?.status === 'Connected' ? '' : 'offline'}`, cloud(bot.provider) ? '↗ Cloud API' : '● Local model'));
    card.append(top, el('h3', '', bot.name), el('p', 'role', bot.role), el('span', 'model-chip', `${labels[bot.provider]} / ${bot.model}`), el('div', 'memory-line', bot.shared_memory ? '▤ Shared memory enabled' : '▤ Private memory only'));
    const actions = el('div', 'card-actions');
    actions.append(button('Start a mission ↗', 'secondary', () => {team = [bot.id]; showView('missions'); $('#mission-prompt').focus();}), button('Edit', 'secondary', () => openBulter(bot)), button('Remove', 'secondary', () => openRemoveBulter(bot)));
    card.append(actions); grid.append(card);
  }
  if (!state.bulters.length) {
    for (const preset of [
      {name: 'Atlas', role: 'Architecture & security', instructions: 'Review architecture with clear assumptions, trust boundaries and practical tradeoffs. Distinguish verified facts from recommendations.'},
      {name: 'Scribe', role: 'Proposals & clear communication', instructions: 'Draft concise professional content. Preserve evidence and qualify unsupported claims. Never invent customer requirements.'},
    ]) {
      const card = el('article', 'card starter');
      card.append(el('span', 'plus', '＋'), el('h3', '', `Meet ${preset.name}`), el('p', '', `${preset.role}. A starting point you can make your own.`), button(`Set up ${preset.name}`, 'secondary', () => openBulter(null, preset)));
      grid.append(card);
    }
  }
  const add = el('article', 'card starter');
  add.append(el('span', 'plus', '＋'), el('h3', '', 'Make room for a specialist'), el('p', '', 'Give a Bulter a purpose, a model, and a way of working.'), button('Create a Bulter', 'secondary', () => openBulter()));
  grid.append(add);
  const removed = state.removed_bulters || [];
  if (removed.length) {
    const panel = el('details', 'panel'); panel.append(el('summary', '', `Removed Bulters (${removed.length})`));
    for (const bot of removed) {
      const row = el('div', 'card-actions'); row.append(el('span', '', bot.name), button('Restore', 'secondary', async () => {
        try { await api(`bulters/${bot.id}/restore`, 'POST'); await refresh(); notify(`${bot.name} restored.`); }
        catch (error) { notify(error.message); }
      })); panel.append(row);
    }
    grid.append(panel);
  }
}
function openRemoveBulter(bot) {
  $('#remove-bulter-id').value = bot.id;
  $('#remove-bulter-title').textContent = `Remove ${bot.name}?`;
  $('#remove-bulter-message').textContent = `Remove ${bot.name} from your active service team?`;
  $('#remove-bulter-form .form-error').textContent = '';
  $('#remove-bulter-dialog').showModal();
}
let approvalTeam = null;
function renderTeam() {
  team = team.filter(id => state.bulters.some(b => b.id === id));
  // Team shortcuts and provider edits bypass the picker. Polling the same route must preserve consent.
  const route = JSON.stringify(team.map(id => {
    const bot = state.bulters.find(b => b.id === id);
    return [id, bot.provider, bot.model];
  }));
  if (route !== approvalTeam) {
    for (const id of ['#cloud-consent', '#attachment-cloud-consent', '#review-partial-output']) {
      const input = $(id);
      if (input) input.checked = false;
    }
    approvalTeam = route;
  }
  $('#team-picker').replaceChildren(...state.bulters.map(bot => {
    const index = team.indexOf(bot.id);
    const option = button(`${index >= 0 ? `${index + 1}. ` : '＋ '}${bot.name}`, `team-option ${index >= 0 ? 'selected' : ''}`, () => {
      if (team.includes(bot.id)) team = team.filter(id => id !== bot.id);
      else if (team.length < 4) team.push(bot.id);
      else return notify('Choose at most four Bulters for one mission.');
      renderTeam();
    });
    option.append(el('small', '', `${labels[bot.provider]} · ${bot.model}`)); return option;
  }));
  if (!state.bulters.length) $('#team-picker').append(el('p', 'empty', 'Create your first Bulter before starting a mission.'));
  $('#team-route').textContent = team.length ? team.map(id => state.bulters.find(b => b.id === id).name).join(' → ') : 'No Bulters selected';
  const useCloud = team.some(id => cloud(state.bulters.find(b => b.id === id).provider));
  $('#cloud-consent-row').hidden = !useCloud;
  $('#cloud-consent').required = useCloud;
  $('#egress-note').textContent = useCloud ? 'Local-only notes will be excluded from ALL steps of this mission, including local steps. Provider keys and model access must be configured.' : 'This mission uses local providers only. No automatic cloud fallback.';
  $('#require-picture-row').hidden = !state.capabilities?.picture_composition;
  $('#compose-presentation-row').hidden = !state.capabilities?.presentation_composition;
  $('#source-citations-row').hidden = !state.capabilities?.source_citations;
  $('#exact-constraints-row').hidden = !state.capabilities?.exact_presentation_constraints;
  $('#timing-input-row').hidden = !state.capabilities?.timing_validation;
  $('#review-criteria-row').hidden = !state.capabilities?.structured_review;
  $('#section-input-row').hidden = !state.capabilities?.section_checkpoints;
  renderRequiredMemory();
  $('#run-mission').disabled = !team.length || state.missions.some(m => ['queued', 'running'].includes(m.status));
}
function renderRequiredMemory() {
  const target = $('#required-memory-picker');
  // Running missions refresh the composer every 1.2 seconds. Preserve the
  // user's disclosure choice instead of repeatedly closing a list being read.
  const unavailableOpen = target.querySelector('details')?.open || false;
  target.hidden = !state.capabilities?.required_memory;
  target.replaceChildren();
  if (target.hidden) return;
  target.append(el('h3', '', 'Required notes'), el('p', 'help', 'Select up to 20 notes to use only these notes in every step. None selected uses automatic retrieval, excluding marked demos. Required notes must be permitted for every selected Bulter.'));
  const bots = team.map(id => state.bulters.find(b => b.id === id));
  const useCloud = bots.some(bot => cloud(bot.provider));
  const unavailable = document.createElement('details');
  unavailable.open = unavailableOpen;
  const unavailableSummary = document.createElement('summary');
  unavailable.append(unavailableSummary);
  let unavailableCount = 0;
  for (const memory of state.memories) {
    if (!memory.active && !requiredMemory.has(memory.id)) continue;
    const allowed = memory.active && bots.length > 0 && (!useCloud || memory.cloud_allowed)
      && bots.every(bot => memory.owner_id === bot.id || (!memory.owner_id && bot.shared_memory));
    const row = el('label', 'check');
    const input = document.createElement('input'); input.type = 'checkbox';
    input.checked = requiredMemory.has(memory.id);
    input.disabled = !allowed && !input.checked;
    input.addEventListener('change', () => {
      if (input.checked && requiredMemory.size >= 20) { input.checked = false; notify('Choose at most 20 required notes.'); return; }
      if (input.checked) requiredMemory.add(memory.id); else requiredMemory.delete(memory.id);
      // A revoked selection can be removed, but cannot be selected again.
      if (!allowed) input.disabled = true;
    });
    const demo = [memory.category, memory.source].some(value => String(value).trim().toLowerCase() === 'demo');
    const category = demo ? 'demo (explicit selection only)' : memory.category || 'reference';
    row.append(input, el('span', '', `${memory.title} · ${category}${allowed ? '' : ' · not permitted for this team'}`));
    // Keep selected notes visible so revoked selections can still be removed.
    // Unselectable notes should not bury the brief and Start mission control.
    if (!allowed && !input.checked) { unavailable.append(row); unavailableCount += 1; }
    else target.append(row);
  }
  if (unavailableCount) {
    unavailableSummary.textContent = `${unavailableCount} notes unavailable for this team`;
    target.append(unavailable);
  }
}
function openMission(identifier) {
  // A stale history action must not clear the current result or focus an empty panel.
  if (!state.missions.some(mission => mission.id === identifier)) return;
  selectedMission = identifier;
  renderDetail();
  const detail = $('#mission-detail');
  if (detail.hidden) return;
  // Explicit selection should reach the result even below a long activity list.
  // Polling still renders in place, without stealing focus or moving the page.
  detail.tabIndex = -1;
  detail.focus({preventScroll: true});
  detail.scrollIntoView({behavior: 'smooth', block: 'start'});
}
function renderAttemptLinks(mission, head) {
  // Retries share the same brief. Follow the recorded chain, never prompt similarity.
  const previous = mission.parent_mission_id && state.missions.find(m => m.id === mission.parent_mission_id);
  const next = state.missions.find(m => m.parent_mission_id === mission.id);
  if (previous) head.append(button('Open previous attempt', 'secondary', () => openMission(previous.id)));
  if (next) head.append(button('Open next attempt', 'secondary', () => openMission(next.id)));
  return next;
}
function renderMissions() {
  $('#mission-list').replaceChildren();
  for (const mission of state.missions) {
    const item = button('', 'mission-item', () => openMission(mission.id));
    item.append(el('span', `badge ${['failed', 'completed_with_issues'].includes(mission.status) ? 'cloud' : ''}`, missionStatusLabel(mission.status)), el('p', '', mission.prompt), el('small', '', `${mission.team.map(b => b.name).join(' → ')} · ${new Date(mission.created).toLocaleString()}`));
    $('#mission-list').append(item);
  }
  if (!state.missions.length) $('#mission-list').append(el('p', 'empty', 'Your first mission starts here. Completed work and interrupted responses will stay in this activity log.'));
  renderDetail();
}
function missionStatusLabel(status) {
  return status === 'completed_with_issues' ? 'Review finished · unresolved issues' : status === 'partial' ? 'Incomplete draft' : status;
}
function renderSectionRecovery(mission, head) {
  const source = state.missions.find(m => m.id === mission.section_source_mission_id);
  if (!source) {
    head.append(el('p', 'help', 'The original section mission is unavailable. Start a new section mission.'));
    return;
  }
  head.append(button('Open original section mission', 'secondary', () => openMission(source.id)));
  if (mission.status !== 'completed_with_issues') return;
  // Recovery creates a child of the source, not of the artifact review.
  const child = state.missions.find(m => m.parent_mission_id === source.id);
  if (child) {
    head.append(button('Open existing recovery attempt', 'secondary', () => openMission(child.id)));
  } else if (source.revision_round >= 2 || source.resume_attempt >= 3) {
    head.append(el('p', 'help', 'The section recovery limit has been reached. Start a new section mission.'));
  } else if (mission.steps.length !== 2 || !mission.steps.every(step =>
      step.status === 'completed' && ['criteria_pass', 'needs_revision'].includes(step.review_state))
      || !mission.steps.some(step => step.review_state === 'needs_revision')) {
    head.append(el('p', 'help', 'Revision requires two valid assessments and at least one revision finding. Open the original section mission to check remaining review attempts.'));
  } else {
    head.append(button('Revise sections from artifact findings', 'secondary', async () => {
      try {
        const revision = await submitMission({}, `missions/${mission.id}/revise-sections`);
        await trackStartedMission(revision);
      } catch (error) { notify(error.message); }
    }));
  }
}
function standardOfficeDownloadAllowed(mission) {
  // Template-edit output is an edit plan; users need the source-preserving download.
  return mission.status === 'completed' && !mission.sections?.length && !mission.review_criteria?.length
    && !(mission.template_id && ['edit', 'reuse_design', 'placeholders'].includes(mission.attachment_mode));
}
function captureOutputSelection(target, missionId) {
  const selection = window.getSelection();
  if (!selection || selection.isCollapsed || target.dataset.missionId !== missionId) return;
  const {anchorNode, focusNode, anchorOffset, focusOffset} = selection;
  if (!anchorNode || anchorNode !== focusNode || anchorNode.nodeType !== Node.TEXT_NODE) return;
  const index = Array.from(target.querySelectorAll('.step-output')).indexOf(anchorNode.parentElement);
  if (index < 0) return;
  // Streaming may extend the draft. Never select replacement text at stale offsets.
  const prefix = anchorNode.data.slice(0, Math.max(anchorOffset, focusOffset));
  return () => {
    const text = target.querySelectorAll('.step-output')[index]?.firstChild;
    if (text?.data?.startsWith(prefix)) {
      selection.setBaseAndExtent(text, anchorOffset, text, focusOffset);
    }
  };
}
function renderDetail() {
  const target = $('#mission-detail');
  const mission = state.missions.find(m => m.id === selectedMission);
  const restoreSelection = captureOutputSelection(target, selectedMission);
  target.dataset.missionId = selectedMission || '';
  // Polling updates the step output while the reader may be inspecting a source.
  const expanded = new Map(Array.from(target.querySelectorAll('details.attachment-card[open]'),
    card => [card.id, card]));
  target.replaceChildren();
  if (!mission) return;
  const panel = el('div', 'panel');
  const head = el('div', 'mission-detail-head');
  head.append(el('h2', '', 'Mission workspace'), el('span', `badge ${mission.status === 'completed_with_issues' ? 'cloud' : ''}`, missionStatusLabel(mission.status)));
  if (['running', 'queued'].includes(mission.status)) head.append(button('Stop mission', 'secondary', async () => {
    try { await api(`missions/${mission.id}/stop`, 'POST'); await refresh(); }
    catch (error) { notify(error.message); }
  }));
  const nextAttempt = renderAttemptLinks(mission, head);
  const officeEdit = ['edit', 'reuse_design'].includes(mission.attachment_mode);
  const soloEdit = officeEdit && mission.team.length === 1 && mission.source_revisions?.attachment?.[mission.template_id];
  if (state.capabilities?.checkpoint_resume && mission.source_revisions
      && (mission.attachment_mode === 'reference' || soloEdit || (officeEdit && mission.review_criteria?.length))
      && ['failed', 'cancelled', 'interrupted'].includes(mission.status)
      && (mission.resume_attempt || 0) < 3 && !nextAttempt) {
    head.append(button(soloEdit ? 'Retry Office edit' : 'Resume unfinished steps', 'secondary', async () => {
      const disclosure = mission.cloud
        ? 'This calls cloud providers again and may incur charges. Approve sending the task, attachments, eligible notes and retained outputs to the selected providers?'
        : soloEdit ? 'Run the local author again on the original Office file? The previous attempt is preserved.'
        : 'Resume with the selected local models? If a required file was never saved, the author will run again. The original attempt is preserved.';
      if (!window.confirm(disclosure)) return;
      try {
        const child = await submitMission({
          cloud_consent: Boolean(mission.cloud), attachment_cloud_consent: Boolean(mission.cloud)
        }, `missions/${mission.id}/resume`);
        await trackStartedMission(child);
      } catch (error) { notify(error.message); }
    }));
  }
  if (mission.attempt_kind === 'section_artifact_review') renderSectionRecovery(mission, head);
  if (state.capabilities?.draft_revision && mission.attempt_kind !== 'section_artifact_review'
      && (mission.status === 'completed_with_issues' || (mission.status === 'completed'
          && mission.sections?.length && mission.duration_budget_seconds != null
          && state.capabilities?.completed_section_recheck))
      && (!mission.sections?.length || state.capabilities?.section_revision)
      && mission.review_criteria?.length && mission.steps.length === 2 * Math.max(1, mission.sections?.length || 0)
      && (mission.revision_round || 0) < 2 && (mission.resume_attempt || 0) < 3
      && !nextAttempt) {
    head.append(button(mission.status === 'completed' ? 'Recheck consistency and revise sections'
      : mission.sections?.length ? 'Revise all sections and review again' : 'Revise draft and review again', 'secondary', async () => {
      const message = mission.cloud
        ? 'Run the author and reviewer again for every section with its complete prior draft and feedback? This sends the task, attachments, eligible notes and outputs to cloud providers and may incur charges.'
        : 'Run the local author and reviewer again for every section using its prior draft and feedback? The original attempt is preserved. At most two revision rounds are allowed.';
      const explanation = mission.status === 'completed'
        ? 'First recheck the retained sections. A new revision runs only if current checks find a contradiction. ' : '';
      if (!window.confirm(explanation + message)) return;
      try {
        const child = await submitMission({cloud_consent: Boolean(mission.cloud), attachment_cloud_consent: Boolean(mission.cloud)}, `missions/${mission.id}/revise`);
        await trackStartedMission(child);
      } catch (error) { notify(error.message); }
    }));
  }
  if (state.capabilities?.combined_section_outline && mission.sections?.length
      && mission.status === 'completed' && mission.section_timing_check?.state === 'pass') {
    head.append(button('Download combined outline (JSON)', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/outline`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = 'bulter-combined-outline.json'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  if (state.capabilities?.section_presentation_inspection && mission.sections?.length
      && mission.status === 'completed' && mission.section_timing_check?.state === 'pass') {
    // The API counts every attempt for this source, including failed and cancelled runs.
    const attempts = state.missions.filter(m => m.section_source_mission_id === mission.id).length;
    if (!mission.cloud && attempts >= 3) {
      head.append(el('p', 'help', 'All three artifact review attempts have been used. Start a new section mission for another review.'));
    } else if (!mission.cloud) head.append(button('Run two local artifact reviews', 'secondary', async () => {
      try {
        const child = await submitMission({}, `missions/${mission.id}/review-section-artifact`);
        await trackStartedMission(child);
      } catch (error) { notify(error.message); }
    }));
    head.append(button('Inspect section PowerPoint (not reviewed)', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/outline/pptx`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = 'bulter-section-inspection-only.pptx'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
    head.append(button('Download section review evidence (JSON)', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/outline/review-text`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = 'bulter-section-review-text.json'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  if (mission.attempt_kind === 'section_artifact_review' && mission.status === 'completed') {
    head.append(button('Download text-reviewed section PowerPoint', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/export/pptx`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = 'bulter-text-reviewed-sections.pptx'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  if (state.capabilities?.artifact_draft_inspection && mission.artifact_id
      && ['completed', 'completed_with_issues', 'failed', 'cancelled', 'interrupted'].includes(mission.status)
      && mission.steps[0]?.status === 'completed') {
    head.append(button('Download draft for inspection (not accepted)', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/artifact/draft`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url;
        a.download = `bulter-review-only-draft.${mission.artifact_format}`; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  if (mission.artifact_id && !mission.template_id && mission.status === 'completed') {
    head.append(button('Download composed PowerPoint draft', 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/export/pptx`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = 'bulter-composed-draft.pptx'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  head.append(button('Export JSON'  , 'secondary', () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify(mission, null, 2)], {type: 'application/json'}));
    const a = document.createElement('a'); a.href = url; a.download = `bulter-mission-${mission.id}.json`; a.click(); URL.revokeObjectURL(url);
  }));
  if (standardOfficeDownloadAllowed(mission)) for (const [format, label] of [['docx', 'Download Word'], ['pptx', 'Download PowerPoint']]) {
    head.append(button(label, 'secondary', async () => {
      try {
        const response = await fetch(`/api/missions/${mission.id}/export/${format}`, {headers: {'X-Bulter-Token': token}});
        if (!response.ok) throw new Error((await response.json()).detail);
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a'); a.href = url; a.download = `bulter-response.${format}`; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { notify(error.message); }
    }));
  }
  panel.append(head, el('p', 'brief', mission.prompt));
  if (mission.attempt_kind === 'section_artifact_review') panel.append(el('p', 'help',
    `Independent local text reviews of section mission ${mission.section_source_mission_id}. Artifact SHA-256: ${mission.section_artifact_sha256}. Visual appearance and user acceptance remain unassessed. To retry, select the original section mission; at most three attempts are allowed.`));
  if (mission.revision_round) panel.append(el('p', 'help', `Draft revision round ${mission.revision_round} of 2. User acceptance remains unassessed.`));
  if (mission.parent_mission_id) panel.append(el('p', 'help', attemptDescription(mission)));
  panel.append(el('p', 'help', 'Acceptance: not assessed. A completed run does not establish factual accuracy, a finished artifact, or your approval.'));
  if (mission.sections?.length) {
    for (const [index, scope] of mission.sections.entries()) {
      const steps = mission.steps.filter(step => step.section_id === `section-${index + 1}`);
      const complete = steps.filter(step => step.status === 'completed').length;
      panel.append(el('p', 'help', `Section ${index + 1}: ${scope} · ${complete}/${mission.team.length} calls completed · acceptance not assessed`));
    }
  }
  if (mission.section_timing_check) {
    const timing = mission.section_timing_check;
    panel.append(el('p', 'help', `Combined section timing: ${timing.state} · ${timing.total_seconds ?? 'unverified'}/${timing.budget_seconds} seconds including all section discussion. Declared timings only; no reviewed deck or acceptance is established.`));
    if (timing.expected_slide_count != null || timing.exact_duration_seconds != null) panel.append(el('p', 'help', `Combined exact targets: ${timing.slide_count ?? 'unverified'}/${timing.expected_slide_count ?? 'unspecified'} slides · ${timing.total_seconds ?? 'unverified'}/${timing.exact_duration_seconds ?? 'unspecified'} seconds.`));
    if (timing.error) panel.append(el('p', 'error', timing.error));
  }
  if (mission.section_consistency_check) {
    const check = mission.section_consistency_check;
    const result = check.state === 'no_signal' ? 'No supported conflict detected' : check.state === 'needs_revision' ? 'Possible conflict needs revision' : 'Could not verify section drafts';
    panel.append(el('p', 'help', `Combined consistency: ${result}. This narrow check does not verify facts or establish acceptance.`));
    for (const finding of check.findings || []) {
      const subject = finding.kind === 'refusal_data_signal' ? 'refusal data and signaling' : 'post-disclosure control';
      panel.append(el('p', 'error', `Possible contradiction in ${subject}:`));
      for (const passage of finding.passages || []) panel.append(el('p', 'help', `${passage.section_id}, slide ${passage.slide_position}, ${passage.field === 'speaker_notes' ? 'speaker notes' : 'body'}: ${passage.text}`));
    }
  }
  if (mission.review_partial_output) panel.append(el('p', 'help', 'Partial-output review enabled: subsequent Bulters may inspect an incomplete draft.'));
  for (const source of mission.source_register || []) panel.append(el('p', 'help', `Source ${source.source_id}: ${source.title} · ${source.origin} · recorded ${source.recorded_at || 'date unavailable'} · SHA-256 ${source.content_sha256}`));
  renderMissionAttachments(mission, panel, expanded);
  if (mission.error) panel.append(el('p', 'error', mission.error));
  for (const [index, step] of mission.steps.entries()) {
    const block = el('div', 'step');
    const title = el('div', 'step-head');
    title.append(el('strong', '', `${index + 1}. ${step.section_scope ? step.section_id + ' · ' : ''}${step.name}`), el('small', '', `${labels[step.provider]} / ${step.model}`), el('span', `badge ${step.status === 'partial' ? 'cloud' : ''}`, missionStatusLabel(step.status)));
    if (mission.attempt_kind === 'recovery' && index < mission.reused_step_count) {
      title.append(el('span', 'badge', 'Reused from previous attempt'));
    }
    const permitted = step.eligible_memory_count == null ? '' : ` of ${step.eligible_memory_count} permitted`;
    block.append(title, el('p', 'help', `Selected notes · ${step.memory_ids.length}${permitted}${step.memory_selection ? ' · ' + step.memory_selection : ''}`));
    for (const note of step.memory_provenance || []) block.append(el('p', 'help', `${note.title} · ${note.category} · ${note.source_path || 'Local memory'} · SHA-256 ${note.revision}`));
    if (step.source_check) block.append(el('p', 'help', `Source references: ${step.source_check.state}. Factual accuracy and claim support remain unassessed.${step.source_check.error ? ' ' + step.source_check.error : ''}`));
    if (step.layout_check) block.append(el('p', 'help', `Section layout: ${step.layout_check.state}. Visual appearance remains unassessed.${step.layout_check.error ? ' ' + step.layout_check.error : ''}`));
    if (step.revision_change_check) {
      const state = step.revision_change_check.state;
      const message = state === 'unchanged' ? 'The author returned the same outline content; formatting changes do not count as a correction.'
        : state === 'changed' ? 'The outline content changed. This does not establish that the requested corrections succeeded.'
        : 'Outline changes could not be verified from complete valid drafts.';
      block.append(el('p', 'help', `Revision comparison: ${message}`));
    }
    if (step.timing_check) {
      const check = step.timing_check;
      block.append(el('p', 'help', `Timing: ${check.state} · ${check.total_seconds ?? 'unverified'} / ${check.budget_seconds} seconds including discussion`));
      if (check.expected_slide_count != null) block.append(el('p', 'help', `Slides: ${check.slide_count ?? 'unverified'}; required exactly ${check.expected_slide_count}.`));
      if (check.exact_duration_seconds != null) block.append(el('p', 'help', `Required total: exactly ${check.exact_duration_seconds} seconds including discussion.`));
      if (check.slide_duration_seconds != null) block.append(el('p', 'help', `Required per slide: ${check.slide_duration_seconds} seconds, with zero discussion time.`));
      if (check.error) block.append(el('p', 'error', check.error));
    }
    if (step.review) {
      block.append(el('p', 'help', `Structured assessment: ${step.review.state} · draft SHA-256 ${step.review.draft_hash}`));
      if (step.review.blocking_checks?.length) block.append(el('p', 'error', `Blocking checks: ${step.review.blocking_checks.join(', ')}`));
      if (step.review.error) block.append(el('p', 'error', step.review.error));
      for (const check of step.review.deterministic_checks || []) {
        if (check.kind === 'forbidden_native_flow_label') {
          const slides = check.slide_positions;
          const finding = slides.length ? `found on slide${slides.length === 1 ? '' : 's'} ${slides.join(', ')}` : 'absent';
          block.append(el('p', slides.length ? 'error' : 'help', `App check — ${check.criterion_id}: forbidden flow label ${finding} in the retained outline.`));
        }
        if (check.kind === 'retained_word_limit') block.append(el('p', 'help', `App check — ${check.criterion_id}: ${check.actual} retained words / maximum ${check.maximum} · ${check.state}. Includes markup and JSON; separate from the model assessment.`));
      }
      for (const item of step.review.criteria) block.append(el('p', 'help', `${item.criterion_id}: ${item.result} — ${item.reason} · Evidence: ${item.evidence_quotes.join(' / ')}`));
    }
    if (step.error) block.append(el('p', 'error', step.error));
    block.append(el('pre', 'step-output', step.output || (['queued', 'running'].includes(step.status) ? 'Waiting for the model’s first words…' : 'No output was retained.')));
    panel.append(block);
  }
  target.append(panel);
  restoreSelection?.();
}
function openMemory(memory = null) {
  $('#memory-form').reset(); $('#memory-form .form-error').textContent = '';
  $('#memory-id').value = memory?.id || '';
  $('#memory-title').value = memory?.title || '';
  $('#memory-content').value = memory?.content || '';
  $('#memory-cloud').checked = memory?.cloud_allowed || false;
  $('#memory-active').checked = memory?.active ?? true;
  $('#memory-category').value = memory?.category || 'reference';
  // Retain a removed owner when editing its note; never silently convert it to shared.
  const removedOwner = (state.removed_bulters || []).filter(b => b.id === memory?.owner_id).map(b => ({...b, name: `${b.name} (removed)`}));
  $('#memory-owner').replaceChildren(...[{id: '', name: 'Shared workspace · opted-in Bulters'}, ...state.bulters, ...removedOwner].map(b => {const o = el('option', '', b.name); o.value = b.id; return o;}));
  $('#memory-owner').value = memory?.owner_id || '';
  $('#memory-dialog-title').textContent = memory ? 'Edit a memory' : 'Add a memory';
  $('#memory-dialog').showModal();
}
function renderMemory() {
  $('#vault-path').textContent = state.obsidian?.exists ? state.obsidian.path : 'Vault not created yet. See the Obsidian setup guide.';
  $('#memory-list').replaceChildren(...state.memories.map(memory => {
    const card = el('article', 'card');
    card.append(el('span', `badge ${memory.cloud_allowed ? 'cloud' : ''}`, memory.active ? (memory.cloud_allowed ? 'Cloud-approved' : 'Local only') : 'Inactive'), el('p', 'help', memory.owner_id ? `Private · ${[...state.bulters, ...(state.removed_bulters || [])].find(b => b.id === memory.owner_id)?.name || 'Unknown'}` : 'Shared workspace'), el('h3', '', memory.title), el('p', 'memory-content', memory.content));
    if (memory.source_type === 'obsidian') card.append(el('p', 'help', `Edit in Obsidian: ${memory.source_path} · Source: ${memory.source}`));
    else card.append(button('Edit memory', 'secondary', () => openMemory(memory)));
    return card;
  }));
  if (!state.memories.length) $('#memory-list').append(el('p', 'empty', 'No memories yet. Add preferences, useful context, or working principles for your team.'));
}
function renderRecommendations() {
  const local = providers.find(p => p.id === 'ollama');
  const installed = new Set(local?.installed_models || local?.models || []);
  // Suggest only discovered chat models. Refreshing must never reassign a saved Bulter.
  const reviewer = ['granite4.2:30b', 'granite4.1:30b'].find(id => local?.models?.includes(id));
  const rows = [
    ['Architecture, PKI and editable diagrams', 'qwen3.8:27b', 'Diagram Bulter for Mermaid text; diagram command for safe SVG'],
    ['Proposals and general technical drafting', 'qwen3.8:27b', 'Assign to a Bulter; provide source notes and verify claims'],
    ['Quick summaries and everyday drafting', 'gemma4:e4b', 'Lightweight first draft; use a reviewer for important work'],
    ['Python, shell and code review', 'devstral-small-2:latest', 'Draft code as text; review and test before execution'],
    ['Document review and second opinion', reviewer, 'Use as a separate review step with the original evidence'],
    ['Alternative reasoning and analysis', 'qwen3.6:35b-a3b', 'Keep as an existing alternative; compare on your own tasks'],
    ['Illustrations and visual concepts', 'FLUX.2 Klein 4B · MFLUX', 'Local illustrations: run the flux command'],
    ['Photorealism and bilingual lettering', 'Z-Image Turbo · MFLUX', 'Local photos: run the photo command; check lettering'],
    ['Future semantic memory retrieval', 'qwen3-embedding:4b', 'Embedding only; current memory search does not use it']
  ];
  $('#model-recommendations').replaceChildren(...rows.map(([work, model, usage]) => {
    const row = el('tr');
    if (!model) {
      const status = local?.status.startsWith('Connected') ? 'No matching chat model' : 'Connection unavailable';
      for (const value of [work, 'Granite 4.2 or 4.1 (30B)', usage, status]) row.append(el('td', '', value));
      return row;
    }
    const availability = local?.status.startsWith('Connected') ? (installed.has(model) ? 'Installed' : 'Not installed') : 'Connection unavailable';
    const imageTask = model.startsWith('FLUX.') ? 'flux' : model.startsWith('Z-Image') ? 'photo' : null;
    const status = imageTask ? (imageEngine?.models?.[imageTask]?.status || 'Image engine status unavailable') : availability;
    for (const value of [work, model, usage, status]) row.append(el('td', '', value));
    return row;
  }));
}
$('#diagram-bulter').addEventListener('click', () => openBulter(null, {name: 'Draftsman', role: 'Architecture and diagram specialist', model: 'qwen3.8:27b', instructions: 'Draft concise Mermaid flowcharts with explicit assumptions. Use only components and relationships supported by the brief and permitted notes. Return diagram source as text, followed by a short explanation. Do not include scripts, links or external resources. Never invent product capabilities.'}));
function renderProviders() {
  renderRecommendations();
  const localModels = providers.filter(p => !p.cloud).flatMap(p => p.models);
  $('#stat-models').textContent = localModels.length;
  $('#model-note').textContent = providers.some(p => !p.cloud && p.status.startsWith('Connected')) ? 'Available on your Mac' : 'Start Ollama or LM Studio';
  $('#provider-grid').replaceChildren(...providers.map(p => {
    const card = el('article', 'card provider-card');
    const top = el('div', 'card-top'); top.append(el('h3', '', p.label), el('span', `badge ${p.cloud ? 'cloud' : ''}`, p.cloud ? 'Cloud' : 'Local'));
    card.append(top, el('p', '', p.status));
    if (p.cloud) {
      card.append(button(p.credential?.configured ? 'Replace API key' : 'Add API key', 'secondary', () => {
        $('#credential-form').reset(); $('#credential-form .form-error').textContent = '';
        $('#credential-provider').value = p.id; $('#credential-title').textContent = `${p.label} API key`;
        $('#credential-dialog').showModal();
      }));
      if (p.credential?.configured) card.append(button('Remove saved key', 'secondary', () => {
        $('#disconnect-provider').value = p.id; $('#disconnect-form .form-error').textContent = '';
        $('#disconnect-title').textContent = `Remove saved ${p.label} key?`; $('#disconnect-dialog').showModal();
      }));
    }
    if (p.image_models?.length) card.append(el('p', 'help', `Image weights: ${p.image_models.join(', ')}. ${p.image_generation_status || 'Inference unverified'}.`));
    if (p.models.length) {
      const list = el('ul'); for (const model of p.models) list.append(el('li', '', model)); card.append(list);
    } else card.append(el('p', '', p.cloud ? 'Assign an exact model ID to a Bulter. API availability and billing depend on your provider account.' : 'Start the local server, then check connections again.'));
    $('#provider-grid').append(card); return card;
  }));
  const images = el('article', 'card provider-card');
  images.append(el('h3', '', 'MFLUX · local pictures'), el('p', 'help', 'Separate Apple Silicon engine. No API key; terminal workflow.'));
  for (const task of ['flux', 'photo']) {
    const model = imageEngine?.models?.[task];
    images.append(el('p', '', `${model?.label || task}: ${model?.status || 'Status unavailable'}`));
  }
  $('#provider-grid').append(images);
}
let refreshSequence = 0;
let appliedSequence = 0;
async function trackStartedMission(mission) {
  // The POST already succeeded. Keep polling even if the first state read fails.
  appliedSequence = ++refreshSequence;
  selectedMission = mission.id;
  state.missions = [mission, ...state.missions.filter(item => item.id !== mission.id)];
  renderTeam();
  renderMissions();
  try { await refresh(); }
  catch { notify('Mission started. Retrying the progress update automatically.'); }
}
async function refresh() {
  // A slow read must not erase a confirmed submission or newer progress.
  const sequence = ++refreshSequence;
  const snapshot = await api('state');
  if (sequence < appliedSequence) return;
  appliedSequence = sequence;
  state = snapshot;
  $('#partial-review-row').hidden = !state.capabilities?.partial_output_review;
  renderBulters(); renderMemory(); renderMissions(); renderTeam();
}
async function connections() {
  $('#refresh-models').disabled = true;
  try { [providers, imageEngine] = await Promise.all([api('providers'), api('image-engine')]); renderProviders(); renderBulters(); if ($('#bulter-dialog').open) providerModels(); }
  catch (error) { notify(error.message); }
  finally { $('#refresh-models').disabled = false; }
}
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => showView(b.dataset.view)));
document.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => document.getElementById(b.dataset.close).close()));
document.querySelectorAll('[data-filter]').forEach(b => b.addEventListener('click', () => { filter = b.dataset.filter; document.querySelectorAll('[data-filter]').forEach(n => {n.classList.toggle('selected', n === b); n.setAttribute('aria-pressed', String(n === b));}); renderBulters(); }));
$('#new-bulter').addEventListener('click', () => openBulter());
$('#new-memory').addEventListener('click', () => openMemory());
$('#sync-obsidian').addEventListener('click', async () => {
  $('#sync-obsidian').disabled = true;
  try { const result = await api('obsidian/sync', 'POST'); await refresh(); notify(`${result.approved} approved notes synced; ${result.deactivated} deactivated.`); }
  catch (error) { notify(error.message); }
  finally { $('#sync-obsidian').disabled = false; }
});
$('#team-mission').addEventListener('click', () => showView('missions'));
$('#refresh-models').addEventListener('click', connections);
$('#bulter-provider').addEventListener('change', () => { $('#bulter-custom-model').value = ''; providerModels(''); });
$('#bulter-model').addEventListener('change', modelEntryMode);
$('#bulter-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = {name: $('#bulter-name').value, role: $('#bulter-role').value, instructions: $('#bulter-instructions').value, provider: $('#bulter-provider').value, model: selectedModel(), shared_memory: $('#bulter-shared').checked, output_tokens: Number($('#bulter-output').value), context_tokens: Number($('#bulter-context').value), thinking: $('#bulter-thinking').value};
  const id = $('#bulter-id').value;
  try { await api(id ? `bulters/${id}` : 'bulters', id ? 'PUT' : 'POST', data); $('#bulter-dialog').close(); await refresh(); notify('Bulter saved. Its model runs only when you start a mission.'); }
  catch (error) { $('#bulter-form .form-error').textContent = error.message; }
});
$('#memory-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = {title: $('#memory-title').value, content: $('#memory-content').value, owner_id: $('#memory-owner').value || null, cloud_allowed: $('#memory-cloud').checked, active: $('#memory-active').checked, category: $('#memory-category').value};
  const id = $('#memory-id').value;
  try { await api(id ? `memories/${id}` : 'memories', id ? 'PUT' : 'POST', data); $('#memory-dialog').close(); await refresh(); notify('Memory saved with your chosen boundaries.'); }
  catch (error) { $('#memory-form .form-error').textContent = error.message; }
});
$('#mission-form').addEventListener('submit', async (event) => {
  event.preventDefault(); $('#run-mission').disabled = true;
  try {
    const partialReview = state.capabilities?.partial_output_review && $('#review-partial-output').checked ? {review_partial_output: true} : {};
    const pictures = state.capabilities?.picture_composition && $('#require-picture').checked ? {require_picture: true} : {};
    const composition = state.capabilities?.presentation_composition && $('#compose-presentation').checked ? {compose_presentation: true} : {};
    const sourceCitations = state.capabilities?.source_citations && $('#require-source-citations').checked ? {require_source_citations: true} : {};
    const exactConstraints = state.capabilities?.exact_presentation_constraints ? {
      ...($('#expected-slide-count').value ? {expected_slide_count: Number($('#expected-slide-count').value)} : {}),
      ...($('#exact-duration').value ? {exact_duration_seconds: Number($('#exact-duration').value)} : {}),
      ...($('#slide-duration').value ? {slide_duration_seconds: Number($('#slide-duration').value)} : {})} : {};
    const timing = state.capabilities?.timing_validation && $('#duration-budget').value ? {duration_budget_seconds: Number($('#duration-budget').value) * 60} : {};
    const reviewCriteria = state.capabilities?.structured_review ? {review_criteria: $('#review-criteria').value.split('\n').map(s => s.trim()).filter(Boolean)} : {};
    const sections = state.capabilities?.section_checkpoints ? {sections: $('#mission-sections').value.split('\n').map(s => s.trim()).filter(Boolean)} : {};
    const allocation = state.capabilities?.section_checkpoints ? $('#section-slide-counts').value.trim() : '';
    if (allocation) {
      if (!/^\d+(\s*,\s*\d+)*$/.test(allocation)) throw new Error('Enter one positive slide count per section, separated by commas.');
      sections.section_slide_counts = allocation.split(',').map(Number);
    }
    const visuals = $('#section-visuals').value.trim();
    if (visuals) sections.section_visuals = visuals.split(',').map(value => value.trim().toLowerCase());
    const requiredNotes = state.capabilities?.required_memory ? {required_memory_ids: [...requiredMemory]} : {};
    if (!approvalTeam) throw new Error('Wait for the team to load before starting.');
    const mission = await submitMission({...requiredNotes, ...sections, ...reviewCriteria, ...timing, ...exactConstraints, ...sourceCitations, ...composition, ...pictures, prompt: $('#mission-prompt').value, bulter_ids: team, expected_team: JSON.parse(approvalTeam), cloud_consent: $('#cloud-consent').checked, ...partialReview, ...connectorMissionOptions(), ...attachmentMissionOptions()});
    clearConnectorSelection(); clearMissionAttachments(); requiredMemory.clear();
    $('#cloud-consent').checked = false; $('#review-partial-output').checked = false;
    await trackStartedMission(mission);
    $('#mission-detail').scrollIntoView({behavior: 'smooth'});
  } catch (error) {
    notify(error.message);
    if (error.status === 412) {
      approvalTeam = null;
      renderTeam();
      try { await refresh(); }
      catch { notify('The team changed. Reload the page before starting another mission.'); }
    } else if (error.status === 400 && requiredMemory.size) {
      // Mission preflight syncs Obsidian. Show revoked notes without silently dropping them.
      try { await refresh(); }
      catch { renderTeam(); notify('Could not refresh required notes. Reload before retrying.'); }
    } else renderTeam();
  }
});
let submissionPending = false;
async function submitMission(body, path = 'missions') {
  if (submissionPending) throw new Error('Wait for the current mission submission to be confirmed.');
  // A prompt can be repeated intentionally. Match only this submission, never its text.
  const id = crypto.randomUUID();
  submissionPending = true;
  try {
    return await api(path, 'POST', {...body, submission_id: id});
  } catch (error) {
    if (error.status && error.status < 500) throw error;
    // A read can race preflight or share the brief outage. Never repeat the POST.
    for (const delay of [0, 400, 1200]) {
      if (delay) await new Promise(resolve => setTimeout(resolve, delay));
      const snapshot = await api('state').catch(() => null);
      const saved = snapshot?.missions?.find(mission => mission.id === id);
      if (saved) return saved;
    }
    throw new Error('Could not confirm submission. Check mission history before retrying to avoid duplicate work.');
  } finally {
    submissionPending = false;
  }
}
async function init() {
  try { await refresh(); await connections(); }
  catch (error) { notify(error.message); }
}
setInterval(async () => {
  if (polling || !state.missions.some(m => ['queued', 'running'].includes(m.status))) return;
  polling = true;
  try { await refresh(); } catch (error) { notify(error.message); } finally { polling = false; }
}, 1200);
init();

async function renderUploads() {
  const documents = await api('documents');
  $('#upload-list').replaceChildren();
  for (const doc of documents.reverse()) {
    const card = el('article', 'card');
    card.append(el('h3', '', doc.filename), el('p', 'help', `${doc.status} · ${doc.chunks.length} memory parts · local only`));
    for (const [i, content] of doc.chunks.entries()) {
      const detail = el('details'); detail.append(el('summary', '', `Part ${i + 1}`), el('pre', 'step-output', content)); card.append(detail);
    }
    if (doc.status === 'draft') card.append(button('Approve all parts as local shared memory', 'primary', async () => {
      try { await api(`documents/${doc.id}/approve`, 'POST'); await renderUploads(); await refresh(); notify('Approved notes imported into Obsidian memory.'); }
      catch (error) { $('#upload-status').textContent = error.message; }
    }));
    $('#upload-list').append(card);
  }
}
$('#upload-document').addEventListener('click', async () => {
  $('#upload-dialog').showModal();
  try { await renderUploads(); } catch (error) { $('#upload-status').textContent = error.message; }
});
$('#extract-document').addEventListener('click', async () => {
  const file = $('#upload-file').files[0];
  if (!file || file.size > 10 * 1024 * 1024) { $('#upload-status').textContent = 'Choose a file up to 10 MB.'; return; }
  $('#extract-document').disabled = true; $('#upload-status').textContent = 'Extracting locally…';
  try {
    const response = await fetch(`/api/documents?filename=${encodeURIComponent(file.name)}`, {method: 'POST', headers: {'X-Bulter-Token': token, 'Content-Type': 'application/octet-stream'}, body: file});
    const data = await response.json(); if (!response.ok) throw new Error(data.detail);
    $('#upload-status').textContent = 'Review the extracted text below. Nothing is used as memory until approved.';
    await renderUploads();
  } catch (error) { $('#upload-status').textContent = error.message; }
  finally { $('#extract-document').disabled = false; }
});

$('#remove-bulter-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const submit = $('#remove-bulter-form button[type="submit"]'); submit.disabled = true;
  try {
    await api(`bulters/${$('#remove-bulter-id').value}`, 'DELETE');
    $('#remove-bulter-dialog').close(); await refresh();
    notify('Bulter removed. You can create a replacement or restore it from Removed Bulters.');
  } catch (error) { $('#remove-bulter-form .form-error').textContent = error.message; }
  finally { submit.disabled = false; }
});

$('#credential-dialog').addEventListener('close', () => $('#credential-form').reset());
$('#credential-dialog').addEventListener('cancel', () => $('#credential-form').reset());
window.addEventListener('pagehide', () => $('#credential-form').reset());
$('#credential-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const field = $('#credential-key');
  const submit = $('#credential-form button[type="submit"]'); submit.disabled = true;
  let secret = field.value; field.value = '';
  try {
    await api(`credentials/${$('#credential-provider').value}`, 'PUT', {api_key: secret});
    $('#credential-dialog').close(); await connections(); notify('Key saved in macOS Keychain. Provider access remains unverified until a mission runs.');
  } catch (error) { $('#credential-form .form-error').textContent = error.message; }
  finally { secret = ''; submit.disabled = false; }
});
$('#disconnect-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const submit = $('#disconnect-form button[type="submit"]'); submit.disabled = true;
  try {
    await api(`credentials/${$('#disconnect-provider').value}`, 'DELETE');
    $('#disconnect-dialog').close(); await connections(); notify('Saved key removed from this instance. Remote key was not revoked.');
  } catch (error) { $('#disconnect-form .form-error').textContent = error.message; }
  finally { submit.disabled = false; }
});
