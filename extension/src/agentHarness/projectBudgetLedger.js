'use strict';

const { BudgetLedger } = require('./budgetLedger');
const { DurableBudgetState } = require('./durableTaskState');

// Native host facade: projections stay write-free until explicit preparation.
// Legacy Memento history is retained in place and never treated as native zero.
class ProjectBudgetLedger {
  constructor(taskStore, policyProvider) {
    this.taskStore = taskStore; this.policyProvider = policyProvider;
    this.current = new BudgetLedger(policyProvider); this.bound = false; this.error = null;
    return new Proxy(this, { get(owner, name, receiver) {
      if (Reflect.has(owner, name)) {
        const value = Reflect.get(owner, name, receiver);
        return typeof value === 'function' ? value.bind(owner) : value;
      }
      const value = owner.current[name];
      if (typeof value !== 'function') return value;
      return (...args) => {
        if (['reserve', 'canAdmit'].includes(name)) { owner.prepare(); owner.taskStore.assertCurrent(); }
        if (name === 'record') {
          if (!owner.bound) throw new Error('native-budget-not-prepared');
          // Settlement remains pinned to the original reservation after a root
          // switch; an unrelated record cannot acquire that exception.
          const row = args[0], reservation = owner.current.reservations.get(row.executionId);
          if (!reservation || reservation.taskId !== row.taskId || reservation.runId !== row.runId) owner.taskStore.assertCurrent();
        }
        if (owner.error) throw owner.error;
        return owner.current[name](...args);
      };
    } });
  }

  prepare() {
    if (this.error) throw this.error;
    this.taskStore.prepare();
    if (this.bound) return;
    try {
      const next = new BudgetLedger(this.policyProvider, {
        persistence: new DurableBudgetState(this.taskStore.projectRoot), ownerBinding: this.taskStore.ownerBinding,
        legacyTaskIds: this.taskStore.preexistingTaskIds
      });
      next.reconcilePreexistingTasks(this.taskStore.preexistingTaskIds);
      this.taskStore.assertCurrent(); this.current = next; this.bound = true;
    } catch (error) { this.error = error; throw error; }
  }

  registerCreatedTask(task) {
    this.prepare(); this.taskStore.assertCurrent();
    if (this.taskStore.createdTasks.get(task.taskId) !== task || this.taskStore.requireTask(task.taskId) !== task) throw new Error('budget-known-zero-requires-native-task-creation');
    this.current._registerCreatedTaskId(task.taskId);
  }
}

module.exports = { ProjectBudgetLedger };
