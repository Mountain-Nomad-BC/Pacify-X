'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { TaskStore } = require('./taskStore');
const { DurableTaskState } = require('./durableTaskState');

const READS = new Set(['listTasks', 'listRuns', 'snapshot', 'requireTask', 'requireRun',
  'requiresRecovery', 'requiresTaskRecovery', 'flush']);
const samePath = (a, b) => process.platform === 'win32' ? a.toLowerCase() === b.toLowerCase() : a === b;

// Host-owned lazy binding. Registration/projection never creates project files.
// A first task mutation prepares the canonical native owner synchronously;
// subsequent writes use its existing durable generation compare-and-swap.
class ProjectTaskStore {
  constructor({ rootsProvider, legacySnapshot = null, legacyRootProvider = () => null }) {
    if (typeof rootsProvider !== 'function' || typeof legacyRootProvider !== 'function') throw new Error('task-project-binding-provider-required');
    this.rootsProvider = rootsProvider;
    this.legacyRootProvider = legacyRootProvider;
    this.legacySnapshot = legacySnapshot;
    this.current = new TaskStore();
    this.preexistingTaskIds = [];
    this.createdTasks = new Map();
    this.projectRoot = null;
    this.projectId = null;
    this.preparationError = null;
    return new Proxy(this, { get: (owner, name, receiver) => {
      if (Reflect.has(owner, name)) {
        const value = Reflect.get(owner, name, receiver);
        return typeof value === 'function' ? value.bind(owner) : value;
      }
      const value = owner.current[name];
      if (typeof value !== 'function') return value;
      return (...args) => {
        const settling = owner.projectRoot && ['updateRun', 'updateTask'].includes(name) && ['cancelled', 'failed'].includes(args[1]?.status);
        // Owned cancellation/failed-run settlement must remain possible after
        // workspace selection changes. New task/effect mutations stay fenced.
        if (!READS.has(name) && !settling) owner.prepare();
        const result = owner.current[name](...args);
        if (name === 'createTask') owner.createdTasks.set(result.taskId, result);
        return result;
      };
    } });
  }

  _selection() {
    const roots = this.rootsProvider();
    if (!Array.isArray(roots) || roots.length !== 1 || typeof roots[0] !== 'string' || !path.isAbsolute(roots[0])) throw new Error('agent-console-requires-one-explicit-project-root');
    return { selected: roots[0], physical: fs.realpathSync(roots[0]) };
  }

  _root() { return this._selection().physical; }

  assertCurrent() {
    if (this.preparationError) throw this.preparationError;
    if (this.projectRoot && !samePath(this._root(), this.projectRoot)) throw new Error('agent-console-project-changed-reload-required');
    this.nativeOwner?.assertProjectIdentity();
  }

  prepare() {
    this.assertCurrent();
    if (this.projectRoot) return;
    try {
      const selection = this._selection();
      const root = selection.physical;
      const disk = new DurableTaskState(selection.selected);
      // Parse source data and its project attribution before advancing a native
      // epoch. Existing native state always wins; legacy data is not replayed
      // on later starts, which could resurrect retired tasks.
      const next = new TaskStore({ persistence: disk });
      if (!next.loadedSnapshot && this.legacySnapshot) {
        const legacy = new TaskStore({ persistence: { load: () => this.legacySnapshot } });
        if (legacy.listTasks().length || legacy.listRuns().length) {
          const legacyRoot = this.legacyRootProvider();
          if (typeof legacyRoot !== 'string' || !samePath(fs.realpathSync(legacyRoot), root)) throw new Error('legacy-task-project-attribution-required');
          next.importLegacySnapshotSync(this.legacySnapshot);
        }
      }
      if (!samePath(this._root(), root)) throw new Error('agent-console-project-changed-during-preparation');
      next.initializeDurableState();
      this.current = next;
      this.nativeOwner = disk;
      this.ownerBinding = disk.ownerBinding;
      this.preexistingTaskIds = next.listTasks().map(task => task.taskId);
      this.projectRoot = root;
      this.projectId = path.basename(root);
    } catch (error) {
      this.preparationError = error;
      throw error;
    }
  }
}

module.exports = { ProjectTaskStore };
