'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { registerAgentConsole } = require('../../extension/src/agentHarness/registerAgentConsole');
const { createExecutionContext } = require('../../extension/src/agentHarness/executionContext');
const root = path.join(process.argv[2], 'source', 'project');
fs.mkdirSync(root, { recursive: true });
const disposable = () => ({ dispose() {} });
const owner = registerAgentConsole({ window: { registerWebviewViewProvider: disposable }, commands: { registerCommand: disposable } },
  { workspaceState: { get: () => undefined, update: async () => {} }, extensionPath: '.' },
  { nativeTaskState: true, workspaceRootsProvider: () => [root], workspaceRootProvider: () => root });
let captured;
owner.harness.workerRegistry.register({ workerId: 'fixture', adapterId: 'controlled', providerId: 'llama.cpp', modelId: 'fixture', displayName: 'Controlled', costClass: 'local', contextLimit: 12000, locality: 'local', capabilities: { coding: 1, planning: 1, review: 1, classification: 1 }, supportedEffectClass: 'READ_ONLY', enabled: true, reliability: 1, latencyClass: 'fast' },
  { runTurn: async input => {
    captured = { sourceRoot: root, context: input.executionContext,
      legacyContext: createExecutionContext({ run: { runId: 'legacy-run', revision: 2, epoch: 3 }, projectId: 'legacy', sessionId: 'legacy-run', providerId: 'llama.cpp', authoritySha256: 'a'.repeat(64), effectBudgetSha256: 'b'.repeat(64) }),
      state: JSON.parse(fs.readFileSync(path.join(root, '.agentic_engineering_os_px/runtime-core/agent-console/task-state.json'), 'utf8')) };
    return { text: 'Controlled native context capture; no provider/network effects' };
  } });
owner.harness.sendTurn({ goal: 'Native bridge ownership regression', message: 'fixture' }).then(() => {
  process.stdout.write(JSON.stringify(captured)); owner.dispose();
}).catch(error => { owner.dispose(); throw error; });
