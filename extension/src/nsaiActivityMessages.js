'use strict';

const { z } = require('zod');

const MESSAGE_SCHEMA_VERSION = 'px.nsai-activity/1.0';
const MAX_MESSAGE_BYTES = 128 * 1024;
const SafeText = z.string().max(512);

const Inbound = z.discriminatedUnion('type', [
  z.object({ schemaVersion: z.literal(MESSAGE_SCHEMA_VERSION), type: z.literal('ready') }).strict(),
  z.object({ schemaVersion: z.literal(MESSAGE_SCHEMA_VERSION), type: z.literal('refresh') }).strict(),
  z.object({
    schemaVersion: z.literal(MESSAGE_SCHEMA_VERSION),
    type: z.literal('askNsai'),
    query: z.string().trim().min(1).max(1000)
  }).strict()
]);

const Event = z.object({
  id: SafeText,
  operation: SafeText,
  status: SafeText,
  occurredAt: z.string().datetime().nullable(),
  localModelId: SafeText.nullable(),
  selectedModelId: SafeText.nullable(),
  referenceCount: z.number().int().nonnegative().nullable(),
  workflowOperationCount: z.number().int().nonnegative().nullable(),
  agentCount: z.number().int().nonnegative().nullable(),
  memoryReferenceCount: z.number().int().nonnegative().nullable(),
  metricsReferenceCount: z.number().int().nonnegative().nullable()
}).strict();

const Snapshot = z.object({
  schemaVersion: z.literal(MESSAGE_SCHEMA_VERSION),
  type: z.literal('snapshot'),
  generatedAt: z.string().datetime(),
  workspace: SafeText,
  activityIntegrity: z.enum(['healthy', 'degraded', 'unavailable']),
  memoryStatus: SafeText,
  metrics: z.object({
    workflowCount: z.number().int().nonnegative().nullable(),
    activeClaimCount: z.number().int().nonnegative().nullable(),
    runnableAgentCount: z.number().int().nonnegative().nullable(),
    providerCount: z.number().int().nonnegative().nullable()
  }).strict(),
  events: z.array(Event).max(50)
}).strict();

const Outbound = z.discriminatedUnion('type', [
  Snapshot,
  z.object({
    schemaVersion: z.literal(MESSAGE_SCHEMA_VERSION),
    type: z.literal('error'),
    code: SafeText,
    detail: SafeText
  }).strict()
]);

function parseBounded(schema, input, label) {
  let serialized;
  try { serialized = JSON.stringify(input); } catch { throw new Error(`${label}-not-serializable`); }
  if (Buffer.byteLength(serialized, 'utf8') > MAX_MESSAGE_BYTES) throw new Error(`${label}-too-large`);
  const result = schema.safeParse(input);
  if (!result.success) throw new Error(`${label}-invalid:${result.error.issues.slice(0, 4).map(issue => `${issue.path.join('.')}:${issue.code}`).join(',')}`);
  return result.data;
}

function validateNsaiInbound(input) { return parseBounded(Inbound, input, 'nsai-inbound-message'); }
function validateNsaiOutbound(input) { return parseBounded(Outbound, input, 'nsai-outbound-message'); }

module.exports = {
  MESSAGE_SCHEMA_VERSION,
  validateNsaiInbound,
  validateNsaiOutbound
};
