'use strict';

const vscode = acquireVsCodeApi();
const schemaVersion = window.__PX_NSAI_PROTOCOL__;
const METRICS = [
  ['Workflow plans', 'workflowCount'],
  ['Active claims', 'activeClaimCount'],
  ['Runnable agents', 'runnableAgentCount'],
  ['Providers', 'providerCount']
];

function send(type, payload = {}) {
  vscode.postMessage({ schemaVersion, type, ...payload });
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function render(snapshot) {
  const integrity = document.getElementById('integrity');
  integrity.textContent = `${snapshot.workspace} · Activity ledger ${snapshot.activityIntegrity} · Memory ${snapshot.memoryStatus}`;
  integrity.dataset.state = snapshot.activityIntegrity;

  const metrics = document.getElementById('metrics');
  metrics.replaceChildren(...METRICS.map(([label, key]) => {
    const card = element('article', 'metric');
    card.append(element('span', 'metric-label', label));
    card.append(element('strong', '', snapshot.metrics[key] == null ? 'Unavailable' : String(snapshot.metrics[key])));
    return card;
  }));

  const events = document.getElementById('events');
  events.replaceChildren();
  if (!snapshot.events.length) {
    events.append(element('li', 'empty', 'No NSAI events have been recorded yet.'));
    return;
  }
  for (const item of snapshot.events) {
    const row = element('li', `event ${item.status}`);
    const heading = element('div', 'event-heading');
    heading.append(element('strong', '', item.operation));
    heading.append(element('span', 'badge', item.status));
    row.append(heading);
    if (item.occurredAt) row.append(element('time', 'subtle', new Date(item.occurredAt).toLocaleString()));
    const details = [];
    if (item.localModelId) details.push(`Local model: ${item.localModelId}`);
    if (item.selectedModelId) details.push(`Chat model: ${item.selectedModelId}`);
    if (item.referenceCount != null) details.push(`References: ${item.referenceCount}`);
    if (item.workflowOperationCount != null) details.push(`Workflow/operation refs: ${item.workflowOperationCount}`);
    if (item.agentCount != null) details.push(`Agent refs: ${item.agentCount}`);
    if (item.memoryReferenceCount != null || item.metricsReferenceCount != null) {
      details.push(`Memory refs: ${item.memoryReferenceCount ?? 0} · Metrics refs: ${item.metricsReferenceCount ?? 0}`);
    }
    if (details.length) row.append(element('p', 'subtle', details.join(' · ')));
    events.append(row);
  }
}

document.getElementById('refresh').addEventListener('click', () => send('refresh'));
document.getElementById('ask-form').addEventListener('submit', event => {
  event.preventDefault();
  const query = document.getElementById('query').value.trim();
  if (!query) return;
  send('askNsai', { query });
});
window.addEventListener('message', event => {
  const message = event.data;
  if (message?.schemaVersion !== schemaVersion) return;
  if (message.type === 'snapshot') render(message);
  if (message.type === 'error') {
    document.getElementById('integrity').textContent = `NSAI activity error: ${message.detail}`;
    document.getElementById('integrity').dataset.state = 'degraded';
  }
});
send('ready');
