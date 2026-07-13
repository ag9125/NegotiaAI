import { useStore } from "../store";
import { AlertTriangle, TrendingUp, Shield } from "lucide-react";

const severityColor = {
  critical: "bg-red-500/20 text-red-300 border-red-500/50",
  high: "bg-orange-500/20 text-orange-300 border-orange-500/50",
  medium: "bg-yellow-500/20 text-yellow-300 border-yellow-500/50",
  low: "bg-emerald-500/20 text-emerald-300 border-emerald-500/50",
};

const deviationBadge = {
  aggressive: "bg-red-500/10 text-red-300",
  standard: "bg-slate-700 text-slate-300",
  favorable: "bg-emerald-500/10 text-emerald-300",
};

export default function ClauseCards() {
  const { clauses, risks, benchmarks } = useStore();
  const risksMap = Object.fromEntries(risks.map((r) => [r.clause_id, r]));
  const benchMap = Object.fromEntries(benchmarks.map((b) => [b.clause_id, b]));

  if (!clauses.length) {
    return (
      <div className="bg-slate-900 rounded-xl p-8 border border-slate-800 text-center text-slate-500">
        <Shield className="w-10 h-10 mx-auto mb-3 text-slate-600" />
        <p>Waiting for agent analysis...</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-lg">
          Analyzed Clauses ({clauses.length})
        </h3>
      </div>

      {clauses.map((c) => {
        const risk = risksMap[c.id];
        const bench = benchMap[c.id];
        return (
          <div
            key={c.id}
            className="bg-slate-900 rounded-xl p-4 border border-slate-800 hover:border-slate-700 transition"
          >
            <div className="flex items-start justify-between gap-3 mb-2">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-semibold text-slate-400">
                    #{c.id}
                  </span>
                  <span className="text-xs uppercase tracking-wide bg-slate-800 px-2 py-0.5 rounded text-slate-300">
                    {c.type.replace(/_/g, " ")}
                  </span>
                </div>
                <p className="text-sm text-slate-200 leading-relaxed">
                  {c.text.length > 200 ? c.text.slice(0, 200) + "…" : c.text}
                </p>
              </div>
              {risk && (
                <span
                  className={`text-xs font-bold px-2 py-1 rounded-md border whitespace-nowrap ${
                    severityColor[risk.severity] || severityColor.medium
                  }`}
                >
                  {risk.severity?.toUpperCase()} · {risk.risk_score}/10
                </span>
              )}
            </div>

            {bench && (
              <div className="flex items-center gap-2 mt-3 text-xs">
                <TrendingUp className="w-3 h-3 text-slate-500" />
                <span className="text-slate-500">Benchmark:</span>
                <span
                  className={`px-1.5 py-0.5 rounded text-xs ${
                    deviationBadge[bench.deviation] || deviationBadge.standard
                  }`}
                >
                  {bench.deviation}
                </span>
                <span className="text-slate-500 truncate">
                  {bench.industry_norm}
                </span>
              </div>
            )}

            {risk?.reasoning && (
              <p className="text-xs text-slate-400 mt-2 italic">
                {risk.reasoning}
              </p>
            )}

            {risk?.red_flags?.length > 0 && (
              <div className="flex items-start gap-2 mt-2">
                <AlertTriangle className="w-3 h-3 text-red-400 mt-0.5 flex-shrink-0" />
                <div className="flex flex-wrap gap-1">
                  {risk.red_flags.map((flag, i) => (
                    <span
                      key={i}
                      className="text-xs bg-red-500/10 text-red-300 px-2 py-0.5 rounded"
                    >
                      {flag}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}