import { useStore } from "../store";
import { Check, X, Bot, ArrowRight } from "lucide-react";
import ReactDiffViewer from "react-diff-viewer-continued";

export default function ApprovalPanel({ onSubmit }) {
  const {
    counterProposals,
    opponentPredictions,
    approvals,
    toggleApproval,
  } = useStore();

  const predMap = Object.fromEntries(
    opponentPredictions.map((p) => [p.clause_id, p])
  );

  if (!counterProposals.length) return null;

  const approvedCount = Object.values(approvals).filter(Boolean).length;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between bg-slate-900 rounded-xl p-4 border border-slate-800">
        <div>
          <h3 className="font-semibold text-lg">Review Counter-Proposals</h3>
          <p className="text-sm text-slate-400">
            {approvedCount} of {counterProposals.length} approved
          </p>
        </div>
        <button
          onClick={() => onSubmit(approvals)}
          className="flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold px-5 py-2.5 rounded-lg transition"
        >
          Generate Email & Redlined Doc
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      {counterProposals.map((cp) => {
        const pred = predMap[cp.clause_id];
        const approved = approvals[cp.clause_id];
        return (
          <div
            key={cp.clause_id}
            className={`bg-slate-900 rounded-xl p-5 border transition ${
              approved
                ? "border-emerald-500/40"
                : "border-slate-800 opacity-60"
            }`}
          >
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs uppercase tracking-wide text-slate-400">
                Clause #{cp.clause_id}
              </span>
              <button
                onClick={() => toggleApproval(cp.clause_id)}
                className={`flex items-center gap-1 px-3 py-1.5 rounded-md text-sm font-semibold transition ${
                  approved
                    ? "bg-emerald-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                {approved ? (
                  <>
                    <Check className="w-4 h-4" /> Approved
                  </>
                ) : (
                  <>
                    <X className="w-4 h-4" /> Rejected
                  </>
                )}
              </button>
            </div>

            <div className="mb-4 rounded-lg overflow-hidden text-xs">
              <ReactDiffViewer
                oldValue={cp.original}
                newValue={cp.proposed}
                splitView={true}
                useDarkTheme={true}
                hideLineNumbers={true}
                showDiffOnly={false}
                leftTitle="Original"
                rightTitle="Proposed"
              />
            </div>

            {cp.email_snippet && (
              <div className="bg-slate-950 rounded-lg p-3 mb-3 border border-slate-800">
                <div className="text-xs text-slate-500 mb-1">
                  Email snippet:
                </div>
                <p className="text-sm text-slate-300 italic">
                  "{cp.email_snippet}"
                </p>
              </div>
            )}

            {pred && (
              <div className="bg-purple-500/5 rounded-lg p-3 border border-purple-500/20">
                <div className="flex items-center gap-2 text-xs text-purple-300 mb-2 font-semibold">
                  <Bot className="w-4 h-4" /> Opponent Simulator Prediction
                </div>
                <div className="space-y-1 text-xs text-slate-300">
                  <div>
                    <span className="text-slate-500">Likely response:</span>{" "}
                    <span className="text-purple-300 font-semibold uppercase">
                      {pred.likely_response}
                    </span>
                  </div>
                  {pred.predicted_counter && (
                    <div>
                      <span className="text-slate-500">Their counter:</span>{" "}
                      <span className="text-slate-300">
                        {pred.predicted_counter}
                      </span>
                    </div>
                  )}
                  {pred.fallback_position && (
                    <div>
                      <span className="text-slate-500">Your fallback:</span>{" "}
                      <span className="text-emerald-400">
                        {pred.fallback_position}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}