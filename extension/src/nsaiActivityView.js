'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { MESSAGE_SCHEMA_VERSION, validateNsaiInbound, validateNsaiOutbound } = require('./nsaiActivityMessages');
const NSAI_STYLES = require('./nsaiActivityCss');
const NSAI_CLIENT_SCRIPT = fs.readFileSync(path.join(__dirname, 'nsaiActivityClient.js'), 'utf8');

function nsaiActivityHtml(webview) {
  const nonce = crypto.randomBytes(18).toString('base64');
  return `<!doctype html>
<html lang="en"><head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'nonce-${nonce}'; script-src 'nonce-${nonce}';">
  <style nonce="${nonce}">${NSAI_STYLES}</style><title>NSAI Activity</title>
</head><body>
  <main id="app" aria-label="Pacify-X NSAI activity">
    <header><div><span class="eyebrow">PACIFY-X · NSAI</span><h1>Activity companion</h1></div><button id="refresh" type="button">Refresh</button></header>
    <p id="integrity" class="status" role="status">Waiting for the local activity ledger…</p>
    <section id="metrics" class="metrics" aria-label="Current PX summaries"></section>
    <section><h2>Recent retrieval and model activity</h2><ol id="events"></ol></section>
    <form id="ask-form">
      <label for="query">Ask NSAI in @px</label>
      <textarea id="query" rows="3" maxlength="1000" required placeholder="Ask about bounded PX workflow, agent, memory, or metrics context"></textarea>
      <button type="submit">Open @px NSAI chat</button>
    </form>
  </main>
  <script nonce="${nonce}">window.__PX_NSAI_PROTOCOL__=${JSON.stringify(MESSAGE_SCHEMA_VERSION)};</script>
  <script nonce="${nonce}">${NSAI_CLIENT_SCRIPT}</script>
</body></html>`;
}

function safeCount(value) {
  return Number.isSafeInteger(value) && value >= 0 ? value : null;
}

function safeDate(value) {
  if (typeof value !== 'string' || !Number.isFinite(Date.parse(value))) return null;
  return new Date(value).toISOString();
}

function projectNsaiActivity({ workspace, snapshot, activity }) {
  const state = snapshot?.coordinationData?.state;
  const claims = Array.isArray(state?.claims) ? state.claims : null;
  const plans = Array.isArray(state?.plans) ? state.plans : null;
  const providers = Array.isArray(snapshot?.provider?.providers) ? snapshot.provider.providers : null;
  const events = (Array.isArray(activity?.events) ? activity.events : []).slice(0, 50).map(event => {
    const metadata = event?.metadata && typeof event.metadata === 'object' && !Array.isArray(event.metadata) ? event.metadata : {};
    return {
      id: String(event?.event_id || '').slice(0, 512),
      operation: String(event?.operation || 'unknown').slice(0, 512),
      status: String(event?.status || 'unknown').slice(0, 512),
      occurredAt: safeDate(event?.timestamp),
      localModelId: typeof metadata.local_model_id === 'string'
        ? metadata.local_model_id.slice(0, 512)
        : String(event?.operation || '').includes('local_model') && typeof metadata.model_id === 'string'
          ? metadata.model_id.slice(0, 512) : null,
      selectedModelId: typeof metadata.selected_model_id === 'string'
        ? metadata.selected_model_id.slice(0, 512)
        : String(event?.operation || '').includes('selected_model') && typeof metadata.model_id === 'string'
          ? metadata.model_id.slice(0, 512) : null,
      referenceCount: safeCount(metadata.reference_count),
      workflowOperationCount: String(event?.operation || '').includes('workflow_operation')
        ? safeCount(metadata.reference_count) : safeCount(metadata.workflow_operation_count),
      agentCount: String(event?.operation || '').includes('agent.retrieved')
        ? safeCount(metadata.reference_count) : safeCount(metadata.agent_count),
      memoryReferenceCount: safeCount(metadata.memory_reference_count),
      metricsReferenceCount: safeCount(metadata.metrics_reference_count)
    };
  });
  return validateNsaiActivityProjection({
    schemaVersion: MESSAGE_SCHEMA_VERSION,
    type: 'snapshot',
    generatedAt: new Date().toISOString(),
    workspace: String(workspace || 'Workspace unavailable').slice(0, 512),
    activityIntegrity: activity?.integrity?.valid === true ? 'healthy' : activity ? 'degraded' : 'unavailable',
    memoryStatus: String(snapshot?.memory?.status || 'unavailable').slice(0, 512),
    metrics: {
      workflowCount: safeCount(plans?.length),
      activeClaimCount: claims ? claims.filter(claim => claim?.status === 'active').length : null,
      runnableAgentCount: safeCount(snapshot?.counts?.agents_runnable_revisions),
      providerCount: safeCount(providers?.length)
    },
    events
  });
}

function validateNsaiActivityProjection(value) {
  return validateNsaiOutbound(value);
}

class NsaiActivityViewProvider {
  constructor(callbacks = {}) {
    this.callbacks = callbacks;
    this.view = null;
    this.disposables = [];
    this.readyCount = 0;
    this.contractRejectionCount = 0;
    this.operationErrorCount = 0;
    this.lastEnvelope = null;
  }

  resolveWebviewView(view) {
    this.view = view;
    const webview = view.webview;
    webview.options = {
      enableScripts: true,
      localResourceRoots: []
    };
    webview.html = nsaiActivityHtml(webview);
    this.disposables.push(webview.onDidReceiveMessage(message => { void this.receive(message); }));
    if (view.onDidDispose) this.disposables.push(view.onDidDispose(() => { this.view = null; }));
  }

  async receive(raw) {
    let message;
    try {
      message = validateNsaiInbound(raw);
    } catch (error) {
      this.contractRejectionCount += 1;
      this.callbacks.onDiagnostic?.(`nsai-view-contract-rejected:${String(error?.message || error).slice(0, 240)}`);
      await this.post({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'error', code: 'contract-rejected', detail: 'The NSAI view message was not accepted.' });
      return;
    }
    try {
      if (message.type === 'ready') this.readyCount += 1;
      if (message.type === 'askNsai') {
        await this.callbacks.onAskNsai?.(message.query);
        return;
      }
      await this.refresh();
    } catch (error) {
      this.operationErrorCount += 1;
      const detail = String(error?.message || error || 'unknown').replace(/[\r\n]+/g, ' ').slice(0, 300);
      this.callbacks.onDiagnostic?.(`nsai-view-operation-failed:${detail}`);
      await this.post({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'error', code: 'refresh-failed', detail });
    }
  }

  async refresh() {
    const snapshot = await this.callbacks.getSnapshot?.();
    const envelope = validateNsaiActivityProjection(snapshot);
    await this.post(envelope);
    this.lastEnvelope = envelope;
    return envelope;
  }

  async post(message) {
    const outbound = validateNsaiOutbound(message);
    if (this.view?.visible !== false) await this.view?.webview.postMessage(outbound);
  }

  inspect() {
    return {
      schema_version: 'px.nsai-activity-view-inspection/1.0',
      resolved: Boolean(this.view),
      ready_count: this.readyCount,
      contract_rejection_count: this.contractRejectionCount,
      operation_error_count: this.operationErrorCount,
      last_generated_at: this.lastEnvelope?.generatedAt || null
    };
  }

  dispose() {
    for (const disposable of this.disposables.splice(0)) disposable?.dispose?.();
    this.view = null;
  }
}

module.exports = {
  NsaiActivityViewProvider,
  nsaiActivityHtml,
  projectNsaiActivity,
  safeCount,
  safeDate
};
