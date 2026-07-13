import { create } from "zustand";

export const useStore = create((set) => ({
  // State
  sessionId: null,
  status: "idle", // idle | uploading | analyzing | hitl | finalizing | done | error
  agentLog: [],
  clauses: [],
  benchmarks: [],
  risks: [],
  strategy: null,
  counterProposals: [],
  opponentPredictions: [],
  approvals: {},
  finalEmail: "",
  docxUrl: "",
  error: "",

  // Actions
  setSession: (id) => set({ sessionId: id }),

  setStatus: (status) => set({ status }),

  updateFromAgent: (node, output) =>
    set((s) => {
      const patch = {};
      if (output.clauses) patch.clauses = output.clauses;
      if (output.benchmarks) {
        patch.benchmarks = [...s.benchmarks, ...output.benchmarks];
      }
      if (output.risks) {
        patch.risks = [...s.risks, ...output.risks];
      }
      if (output.strategy) patch.strategy = output.strategy;
      if (output.counter_proposals) {
        patch.counterProposals = output.counter_proposals;
      }
      if (output.opponent_predictions) {
        patch.opponentPredictions = output.opponent_predictions;
      }
      if (output.agent_log) {
        patch.agentLog = [...s.agentLog, ...output.agent_log];
      }
      return patch;
    }),

  setHitl: (proposals, predictions) =>
    set({
      status: "hitl",
      counterProposals: proposals,
      opponentPredictions: predictions,
      approvals: Object.fromEntries(
        proposals.map((p) => [p.clause_id, true])
      ),
    }),

  toggleApproval: (clauseId) =>
  set((s) => ({
    approvals: {
      ...s.approvals,
      [clauseId]: !s.approvals[clauseId],
    },
  })),

  setFinal: (email, url) =>
    set({ finalEmail: email, docxUrl: url, status: "done" }),

  setError: (msg) => set({ error: msg, status: "error" }),

  reset: () =>
    set({
      sessionId: null,
      status: "idle",
      agentLog: [],
      clauses: [],
      benchmarks: [],
      risks: [],
      strategy: null,
      counterProposals: [],
      opponentPredictions: [],
      approvals: {},
      finalEmail: "",
      docxUrl: "",
      error: "",
    }),
}));