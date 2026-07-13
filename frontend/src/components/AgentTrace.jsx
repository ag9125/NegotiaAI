import { useStore } from "../store";
import { Activity, CheckCircle2 } from "lucide-react";
import { useEffect, useRef } from "react";

export default function AgentTrace() {
  const { agentLog, status } = useStore();
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [agentLog]);

  const isActive = status === "analyzing" || status === "finalizing";

  return (
    <div className="bg-slate-900 rounded-xl p-5 border border-slate-800 sticky top-6">
      <div className="flex items-center gap-2 mb-4">
        <Activity
          className={`w-5 h-5 ${
            isActive ? "text-emerald-400 animate-pulse" : "text-slate-500"
          }`}
        />
        <h3 className="font-semibold">Agent Activity</h3>
        <span className="ml-auto text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-400">
          {status}
        </span>
      </div>

      <div
        ref={scrollRef}
        className="space-y-2 max-h-[500px] overflow-y-auto font-mono text-sm pr-2"
      >
        {agentLog.length === 0 && (
          <p className="text-slate-500 italic">Waiting for contract upload...</p>
        )}
        {agentLog.map((log, i) => (
          <div
            key={i}
            className="flex items-start gap-2 text-slate-300 py-1 border-b border-slate-800/50 last:border-0"
          >
            <CheckCircle2 className="w-4 h-4 text-emerald-400 mt-0.5 flex-shrink-0" />
            <span>{log}</span>
          </div>
        ))}
        {isActive && (
          <div className="flex items-center gap-2 text-emerald-400 animate-pulse">
            <span>working...</span>
          </div>
        )}
      </div>
    </div>
  );
}