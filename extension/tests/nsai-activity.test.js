'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { runNsaiContext, normalizeReferences, LOCAL_MODEL_ID } = require('../src/nsaiChat');
const { MESSAGE_SCHEMA_VERSION, validateNsaiInbound, validateNsaiOutbound } = require('../src/nsaiActivityMessages');
const { NsaiActivityViewProvider, nsaiActivityHtml, projectNsaiActivity } = require('../src/nsaiActivityView');

function fakeVscode() {
  return {
    lm: {
      selectChatModels: async () => [{
        id: 'admitted-profile-1',
        vendor: 'pacify-x',
        maxInputTokens: 2000,
        maxOutputTokens: 100,
        countTokens: async value => value.length,
        sendRequest: async () => ({
          text: (async function* () { yield 'Bounded'; yield ' PX summary.'; })()
        })
      }]
    },
    LanguageModelChatMessage: { User: value => ({ role: 'user', value }) }
  };
}

function validRetrieval() {
  return {
    schema_version: 'px.chat-context-retrieval/1.0',
    authority_granted: false,
    receipt_sha256: 'a'.repeat(64),
    unavailable_sources: [{ source: 'nsai', reason: 'ValueError' }],
    refs: [
      { refId: 'ref-workflow', kind: 'workflow-operation', label: 'Workflow', source: 'px', content: '{"authority_granted":false}' },
      { refId: 'ref-agent', kind: 'agent', label: 'Agent', source: 'px', content: '{"authority_granted":false}' },
      { refId: 'ref-memory', kind: 'memory', label: 'Memory', source: 'px', content: '{"authority_granted":false}' },
      { refId: 'ref-metrics', kind: 'metrics', label: 'Metrics', source: 'px', content: '{"authority_granted":false}' }
    ]
  };
}

test('NSAI retrieval uses the admitted local profile, bounds synthesis, and records each stage', async () => {
  const observed = [];
  let localPrompt;
  const workspaceSummaryRefs = ['workflow-operation-summary', 'agent-summary', 'memory-summary', 'metrics-summary'].map((kind, index) => ({
    refId: `snapshot-${index}`,
    kind,
    label: kind,
    source: 'vscode-current-snapshot',
    authority: 'status-only',
    content: '{"authority_granted":false}'
  }));
  const vscode = fakeVscode();
  const model = vscode.lm.selectChatModels;
  vscode.lm.selectChatModels = async request => {
    assert.deepEqual(request, { vendor: 'pacify-x' });
    const models = await model();
    const send = models[0].sendRequest;
    models[0].sendRequest = async (messages, options, token) => {
      localPrompt = messages[0].value;
      assert.equal(options.modelOptions.maxOutputTokens, 100);
      assert.equal(token, 'cancel-token');
      return send(messages, options, token);
    };
    return models;
  };
  const result = await runNsaiContext({
    vscode,
    modelFabricClient: {
      retrieveContext: async (payload, token) => {
        assert.deepEqual(payload, { query: 'Summarize active workflow and agent health', max_bytes: 24 * 1024 });
        assert.equal(token, 'cancel-token');
        return validRetrieval();
      },
      listModels: async () => ({
        schema_version: 'px.vscode-model-list/1.0',
        authority_granted: false,
        models: [{ model_id: LOCAL_MODEL_ID, bridge_kind: 'local', available: true, tool_calling: false, profile_id: 'admitted-profile-1' }]
      })
    },
    query: 'Summarize active workflow and agent health',
    token: 'cancel-token',
    correlationId: 'test-correlation',
    observeActivity: event => { observed.push(event); return { recorded: true }; },
    workspaceSummaryRefs
  });

  assert.equal(result.synthesis.summary, 'Bounded PX summary.');
  assert.deepEqual(result.unavailableSources, ['nsai:ValueError']);
  assert.deepEqual(result.counts, { workflow_operation: 2, agent: 2, memory: 2, metrics: 2 });
  assert.match(localPrompt, /workflow-operation/);
  assert.deepEqual(observed.map(event => [event.operation, event.status]), [
    ['nsai.context.retrieval', 'started'],
    ['nsai.context.retrieval', 'succeeded'],
    ['nsai.workflow_operation.retrieved', 'observed'],
    ['nsai.agent.retrieved', 'observed'],
    ['nsai.memory_metrics.observed', 'observed'],
    ['nsai.local_model.synthesis', 'started'],
    ['nsai.local_model.synthesis', 'succeeded']
  ]);
  assert.equal(observed[0].metadata.query_sha256.length, 64);
  assert.equal(JSON.stringify(observed).includes('Summarize active workflow'), false);
});

test('NSAI reports synthesis failure under its own stage and does not mislabel retrieval', async () => {
  const observed = [];
  await assert.rejects(runNsaiContext({
    vscode: fakeVscode(),
    modelFabricClient: {
      retrieveContext: async () => validRetrieval(),
      listModels: async () => { throw new Error('model catalog unavailable'); }
    },
    query: 'Summarize current state',
    token: null,
    correlationId: 'failure-correlation',
    observeActivity: event => { observed.push(event); return { recorded: true }; }
  }), /model catalog unavailable/);
  assert.equal(observed.find(event => event.operation === 'nsai.context.retrieval' && event.status === 'succeeded')?.status, 'succeeded');
  assert.equal(observed.find(event => event.operation === 'nsai.local_model.synthesis' && event.status === 'failed')?.status, 'failed');
  assert.equal(observed.some(event => event.operation === 'nsai.context.retrieval' && event.status === 'failed'), false);
});

test('NSAI rejects malformed or oversized retrieval references and unavailable-source records', async () => {
  assert.throws(() => normalizeReferences([{ refId: '', content: 'no identity' }]), /reference-0-id/);
  assert.throws(() => normalizeReferences([{ refId: 'id', content: 'x'.repeat(32 * 1024 + 1) }]), /content/);
  await assert.rejects(runNsaiContext({
    vscode: fakeVscode(),
    modelFabricClient: {
      retrieveContext: async () => ({ ...validRetrieval(), unavailable_sources: [{ source: {}, reason: 'Error' }] }),
      listModels: async () => { throw new Error('must not enumerate after invalid retrieval'); }
    },
    query: 'Check bounded context',
    token: null,
    correlationId: 'invalid-correlation',
    observeActivity: () => ({ recorded: true })
  }), /unavailable-source/);
});

test('NSAI activity protocol is strict and bounds both directions', () => {
  assert.equal(validateNsaiInbound({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'ready' }).type, 'ready');
  assert.equal(validateNsaiInbound({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'askNsai', query: 'Summarize PX' }).query, 'Summarize PX');
  assert.throws(() => validateNsaiInbound({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'refresh', query: 'unexpected' }), /invalid/);
  assert.throws(() => validateNsaiInbound({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'askNsai', query: 'x'.repeat(1001) }), /invalid/);
  assert.throws(() => validateNsaiOutbound({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'snapshot', content: 'not admitted' }), /invalid/);
});

test('NSAI activity projection includes only bounded metadata, current summaries, and safe workspace labels', () => {
  const projected = projectNsaiActivity({
    workspace: 'local-project',
    snapshot: {
      memory: { status: 'available' },
      counts: { agents_runnable_revisions: 2 },
      provider: { providers: [{ id: 'local' }] },
      coordinationData: { state: { plans: [{ id: 'plan' }], claims: [{ status: 'active' }] } }
    },
    activity: {
      integrity: { valid: true },
      events: [{
        event_id: 'event-1', operation: 'nsai.local_model.synthesis', status: 'succeeded',
        timestamp: '2026-11-21T12:00:00.000Z',
        metadata: { model_id: LOCAL_MODEL_ID, reference_count: 4, content: 'must not be projected' }
      }]
    }
  });
  assert.equal(projected.workspace, 'local-project');
  assert.equal(projected.activityIntegrity, 'healthy');
  assert.deepEqual(projected.metrics, { workflowCount: 1, activeClaimCount: 1, runnableAgentCount: 2, providerCount: 1 });
  assert.equal(projected.events[0].localModelId, LOCAL_MODEL_ID);
  assert.equal(JSON.stringify(projected).includes('must not be projected'), false);
  assert.equal(JSON.stringify(projected).includes('C:\\'), false);
  assert.equal(validateNsaiOutbound(projected).type, 'snapshot');
});

test('NSAI activity view refreshes on ready and dispatches validated chat questions', async () => {
  const posted = [];
  const queries = [];
  const provider = new NsaiActivityViewProvider({
    getSnapshot: async () => projectNsaiActivity({ workspace: 'test', snapshot: null, activity: null }),
    onAskNsai: async query => { queries.push(query); }
  });
  provider.view = { visible: true, webview: { postMessage: async message => { posted.push(message); } } };
  await provider.receive({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'ready' });
  await provider.receive({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'askNsai', query: 'Summarize workflow state' });
  assert.equal(posted[0].type, 'snapshot');
  assert.deepEqual(queries, ['Summarize workflow state']);
  assert.equal(provider.inspect().ready_count, 1);
  await provider.receive({ schemaVersion: MESSAGE_SCHEMA_VERSION, type: 'refresh', unexpected: true });
  assert.equal(provider.inspect().contract_rejection_count, 1);
  assert.equal(posted.at(-1).type, 'error');
});

test('NSAI webview uses nonce-only inline assets and renders snapshots without HTML injection', () => {
  const webview = {};
  const html = nsaiActivityHtml(webview);
  assert.match(html, /default-src 'none'/);
  assert.doesNotMatch(html, /unsafe-inline|unsafe-eval/);
  assert.match(html, /style-src 'nonce-[^']+'/);
  assert.match(html, /script-src 'nonce-[^']+'/);
  assert.doesNotMatch(html, /<link|src="webview:/);

  const ids = ['integrity', 'metrics', 'events', 'refresh', 'ask-form', 'query'];
  const elements = new Map(ids.map(id => [id, {
    id, children: [], dataset: {}, listeners: {},
    append(...items) { this.children.push(...items); },
    replaceChildren(...items) { this.children = items; },
    addEventListener(type, listener) { this.listeners[type] = listener; }
  }]));
  const windowListeners = {};
  const sent = [];
  const document = {
    getElementById: id => elements.get(id),
    createElement: tag => ({
      tag, children: [], dataset: {},
      append(...items) { this.children.push(...items); }
    })
  };
  const window = {
    __PX_NSAI_PROTOCOL__: MESSAGE_SCHEMA_VERSION,
    addEventListener: (type, listener) => { windowListeners[type] = listener; }
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '..', 'src', 'nsaiActivityClient.js'), 'utf8'), {
    acquireVsCodeApi: () => ({ postMessage: message => { sent.push(message); } }),
    document,
    window,
    Date
  });
  assert.equal(sent[0].type, 'ready');
  windowListeners.message({ data: {
    schemaVersion: MESSAGE_SCHEMA_VERSION,
    type: 'snapshot',
    generatedAt: '2026-11-21T12:00:00.000Z',
    workspace: '<img src=x>',
    activityIntegrity: 'healthy',
    memoryStatus: 'available',
    metrics: { workflowCount: 1, activeClaimCount: 2, runnableAgentCount: 3, providerCount: null },
    events: [{
      id: 'event-1', operation: '<script>bad</script>', status: 'succeeded',
      occurredAt: null, localModelId: null, selectedModelId: null, referenceCount: 2,
      workflowOperationCount: 1, agentCount: 1, memoryReferenceCount: 1, metricsReferenceCount: 1
    }]
  } });
  assert.equal(elements.get('integrity').textContent.includes('<img'), true);
  assert.equal(elements.get('events').children[0].children[0].children[0].textContent, '<script>bad</script>');
  assert.equal(elements.get('metrics').children[3].children[1].textContent, 'Unavailable');

  let prevented = false;
  elements.get('query').value = 'Summarize NSAI';
  elements.get('ask-form').listeners.submit({ preventDefault() { prevented = true; } });
  assert.equal(prevented, true);
  assert.equal(sent.at(-1).type, 'askNsai');
  assert.equal(sent.at(-1).query, 'Summarize NSAI');
});
