'use strict';

const crypto = require('crypto');

const LOCAL_MODEL_ID = 'qwen35-4b-operator';
const MAX_QUERY_CHARS = 1000;
const MAX_CONTEXT_BYTES = 32 * 1024;
const MAX_RETRIEVAL_BYTES = 24 * 1024;
const MAX_LOCAL_OUTPUT_BYTES = 8 * 1024;
const MAX_REFERENCES = 32;
const MAX_LOCAL_OUTPUT_TOKENS = 384;

function boundedText(value, limit, field) {
  if (typeof value !== 'string' || value.length > limit) throw new Error(`nsai-context-invalid:${field}`);
  return value;
}

function optionalText(value, fallback, limit, field) {
  return value == null ? fallback : boundedText(value, limit, field);
}

function normalizeReferences(value) {
  if (!Array.isArray(value) || value.length > MAX_REFERENCES) throw new Error('nsai-context-invalid:references');
  const refs = value.map((item, index) => {
    if (!item || typeof item !== 'object' || Array.isArray(item)) throw new Error(`nsai-context-invalid:reference-${index}`);
    const refId = boundedText(item.refId ?? item.ref_id ?? '', 240, 'ref-id');
    if (!refId) throw new Error(`nsai-context-invalid:reference-${index}-id`);
    return {
      ref_id: refId,
      kind: optionalText(item.kind, 'unknown', 120, 'kind'),
      label: optionalText(item.label, '', 500, 'label'),
      source: optionalText(item.source, '', 240, 'source'),
      authority: optionalText(item.authority, 'status-only', 120, 'authority'),
      content: optionalText(item.content, '', MAX_CONTEXT_BYTES, 'content')
    };
  });
  if (Buffer.byteLength(JSON.stringify(refs), 'utf8') > MAX_CONTEXT_BYTES) {
    throw new Error('nsai-context-exceeds-bound');
  }
  return refs;
}

function localProfile(catalog) {
  if (catalog?.schema_version !== 'px.vscode-model-list/1.0' ||
      catalog.authority_granted !== false || !Array.isArray(catalog.models) ||
      catalog.models.length > 256) {
    throw new Error('nsai-model-catalog-invalid');
  }
  const matches = catalog.models.filter(model =>
    model?.model_id === LOCAL_MODEL_ID && model.bridge_kind === 'local' &&
    model.available === true && model.tool_calling !== true &&
    typeof model.profile_id === 'string' && model.profile_id.length > 0
  );
  if (matches.length !== 1) throw new Error('nsai-small-local-model-unavailable');
  return matches[0];
}

async function localSynthesis(vscode, catalogRow, refs, query, token) {
  if (!vscode.lm?.selectChatModels) throw new Error('nsai-language-model-api-unavailable');
  const candidates = await vscode.lm.selectChatModels({ vendor: 'pacify-x' });
  const models = (Array.isArray(candidates) ? candidates : []).filter(model =>
    model?.id === catalogRow.profile_id && model.vendor === 'pacify-x'
  );
  if (models.length !== 1) throw new Error('nsai-small-local-model-not-selectable');

  const model = models[0];
  if (!Number.isSafeInteger(model.maxInputTokens) || model.maxInputTokens < 1 ||
      !Number.isSafeInteger(model.maxOutputTokens) || model.maxOutputTokens < 1 ||
      typeof model.countTokens !== 'function' || typeof model.sendRequest !== 'function') {
    throw new Error('nsai-small-local-model-contract-invalid');
  }
  const prompt = [
    'You are the read-only local NSAI interpreter for Pacify-X.',
    'Summarize only the supplied PX evidence. Do not infer permissions, call tools, perform actions, or claim to update canonical memory. Identify missing or unavailable sources.',
    `Question:\n${query}`,
    `Mapped PX workflow, operation, agent, memory, and metrics references:\n${JSON.stringify(refs)}`
  ].join('\n\n');
  if (Buffer.byteLength(prompt, 'utf8') > MAX_CONTEXT_BYTES) throw new Error('nsai-local-prompt-exceeds-bound');
  const inputTokens = await model.countTokens(prompt, token);
  if (!Number.isSafeInteger(inputTokens) || inputTokens < 0 || inputTokens > model.maxInputTokens) {
    throw new Error('nsai-local-prompt-exceeds-model-context');
  }
  const maxOutputTokens = Math.min(MAX_LOCAL_OUTPUT_TOKENS, model.maxOutputTokens);
  const response = await model.sendRequest(
    [vscode.LanguageModelChatMessage.User(prompt)],
    {
      justification: 'Synthesize bounded Pacify-X retrieval context with the admitted local model.',
      modelOptions: { temperature: 0, maxOutputTokens }
    },
    token
  );
  if (!response?.text || typeof response.text[Symbol.asyncIterator] !== 'function') {
    throw new Error('nsai-local-model-response-invalid');
  }
  let summary = '';
  for await (const chunk of response.text) {
    summary += String(chunk);
    if (Buffer.byteLength(summary, 'utf8') > MAX_LOCAL_OUTPUT_BYTES) {
      throw new Error('nsai-local-output-exceeds-bound');
    }
  }
  summary = summary.trim();
  if (!summary) throw new Error('nsai-local-model-response-empty');
  return { summary, profileId: catalogRow.profile_id, modelId: LOCAL_MODEL_ID, inputTokens };
}

function emitNsaiActivity(observeActivity, operation, status, correlationId, metadata = {}) {
  if (typeof observeActivity !== 'function') throw new Error('nsai-activity-observer-unavailable');
  const result = observeActivity({
    category: 'nsai',
    operation,
    status,
    source: 'pacify-x-nsai',
    effect: 'observe',
    correlationId,
    metadata
  });
  if (result?.recorded !== true) {
    throw new Error(`nsai-activity-not-recorded:${String(result?.reason || 'unknown')}`);
  }
}

function kindCounts(refs) {
  return refs.reduce((counts, ref) => {
    const kind = ref.kind.toLowerCase();
    if (/workflow|plan|orchestration/.test(kind)) counts.workflow_operation += 1;
    if (/agent|worker/.test(kind)) counts.agent += 1;
    if (/memory/.test(kind)) counts.memory += 1;
    if (/metric|telemetry|health/.test(kind)) counts.metrics += 1;
    return counts;
  }, { workflow_operation: 0, agent: 0, memory: 0, metrics: 0 });
}

async function runNsaiContext({ vscode, modelFabricClient, query, token, observeActivity, correlationId, workspaceSummaryRefs = [] }) {
  if (typeof query !== 'string') throw new Error('nsai-query-invalid');
  const normalizedQuery = query.trim();
  if (!normalizedQuery || normalizedQuery.length > MAX_QUERY_CHARS) throw new Error('nsai-query-invalid');
  const querySha256 = crypto.createHash('sha256').update(normalizedQuery, 'utf8').digest('hex');
  emitNsaiActivity(observeActivity, 'nsai.context.retrieval', 'started', correlationId, {
    query_sha256: querySha256,
    max_bytes: MAX_RETRIEVAL_BYTES,
    sources: ['workflows', 'operations', 'agents', 'memory', 'metrics']
  });

  let retrieval;
  let refs;
  let unavailableSources;
  let counts;
  try {
    retrieval = await modelFabricClient.retrieveContext(
      { query: normalizedQuery, max_bytes: MAX_RETRIEVAL_BYTES },
      token
    );
    if (retrieval?.schema_version !== 'px.chat-context-retrieval/1.0' ||
        retrieval.authority_granted !== false || !Array.isArray(retrieval.refs)) {
      throw new Error('nsai-retrieval-contract-invalid');
    }
    if (!Array.isArray(workspaceSummaryRefs) || workspaceSummaryRefs.length > 4) {
      throw new Error('nsai-workspace-summary-contract-invalid');
    }
    refs = normalizeReferences([...retrieval.refs, ...workspaceSummaryRefs]);
    if (retrieval.unavailable_sources != null && !Array.isArray(retrieval.unavailable_sources)) {
      throw new Error('nsai-retrieval-contract-invalid');
    }
    unavailableSources = (retrieval.unavailable_sources || []).slice(0, 32).map((item, index) => {
      if (!item || typeof item !== 'object' || Array.isArray(item)) throw new Error(`nsai-context-invalid:unavailable-source-${index}`);
      const source = boundedText(item.source, 120, 'unavailable-source');
      const reason = boundedText(item.reason, 80, 'unavailable-reason');
      return `${source}:${reason}`;
    });
    counts = kindCounts(refs);
  } catch (error) {
    emitNsaiActivity(observeActivity, 'nsai.context.retrieval', 'failed', correlationId, {
      error_type: String(error?.name || 'Error').slice(0, 80)
    });
    throw error;
  }
  emitNsaiActivity(observeActivity, 'nsai.context.retrieval', 'succeeded', correlationId, {
    reference_count: refs.length,
    unavailable_sources: unavailableSources,
    receipt_sha256: /^[a-f0-9]{64}$/.test(retrieval.receipt_sha256 || '') ? retrieval.receipt_sha256 : null
  });
  emitNsaiActivity(observeActivity, 'nsai.workflow_operation.retrieved', 'observed', correlationId, {
    reference_count: counts.workflow_operation
  });
  emitNsaiActivity(observeActivity, 'nsai.agent.retrieved', 'observed', correlationId, {
    reference_count: counts.agent
  });
  emitNsaiActivity(observeActivity, 'nsai.memory_metrics.observed', 'observed', correlationId, {
    memory_reference_count: counts.memory,
    metrics_reference_count: counts.metrics
  });

  emitNsaiActivity(observeActivity, 'nsai.local_model.synthesis', 'started', correlationId, {
    model_id: LOCAL_MODEL_ID,
    reference_count: refs.length
  });
  try {
    const catalog = await modelFabricClient.listModels(token);
    const profile = localProfile(catalog);
    const synthesis = await localSynthesis(vscode, profile, refs, normalizedQuery, token);
    emitNsaiActivity(observeActivity, 'nsai.local_model.synthesis', 'succeeded', correlationId, {
      model_id: synthesis.modelId,
      profile_id: synthesis.profileId,
      input_tokens: synthesis.inputTokens,
      output_bytes: Buffer.byteLength(synthesis.summary, 'utf8')
    });
    return { refs, unavailableSources, counts, synthesis };
  } catch (error) {
    emitNsaiActivity(observeActivity, 'nsai.local_model.synthesis', 'failed', correlationId, {
      error_type: String(error?.name || 'Error').slice(0, 80)
    });
    throw error;
  }
}

module.exports = {
  LOCAL_MODEL_ID,
  MAX_QUERY_CHARS,
  MAX_CONTEXT_BYTES,
  normalizeReferences,
  localProfile,
  emitNsaiActivity,
  kindCounts,
  runNsaiContext
};
