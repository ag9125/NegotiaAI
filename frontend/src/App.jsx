import { Sparkles, AlertCircle } from "lucide-react";
import { useStore } from "./store";
import { useAgentStream } from "./useAgentStream";
import Uploader from "./components/Uploader";
import AgentTrace from "./components/AgentTrace";
import ClauseCards from "./components/ClauseCards";
import ApprovalPanel from "./components/ApprovalPanel";
import ResultPanel from "./components/ResultPanel";

export default function App() {
  const { sessionId, status, error } = useStore();
  const { sendApprovals } = useAgentStream(sessionId);

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="border-b border-slate-800 px-6 py-4 bg-slate-950/50 backdrop-blur sticky top-0 z-10">
        <div className="max-w-7xl mx-auto flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-emerald-500 to-cyan-500 flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-slate-950" />
          </div>
          <div>
            <h1 className="text-lg font-bold">NegotiaAI</h1>
            <p className="text-xs text-slate-400">
              Multi-Agent Contract Negotiation Copilot
            </p>
          </div>
          <div className="ml-auto flex items-center gap-2 text-xs text-slate-500">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            {sessionId ? `Session: ${sessionId}` : "Ready"}
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="max-w-7xl mx-auto px-6 py-8 space-y-6">
        {error && (
          <div className="flex items-center gap-3 bg-red-500/10 border border-red-500/50 rounded-lg p-4 text-red-300">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <div>
              <div className="font-semibold">Error</div>
              <div className="text-sm">{error}</div>
            </div>
          </div>
        )}

        {!sessionId && <Uploader />}

        {sessionId && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              {status === "hitl" && <ApprovalPanel onSubmit={sendApprovals} />}
              {status === "done" && <ResultPanel />}
              {status !== "hitl" && status !== "done" && <ClauseCards />}
            </div>
            <div className="space-y-6">
              <AgentTrace />
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 px-6 py-4 mt-12 text-center text-xs text-slate-500">
        Built with LangGraph · Groq · CUAD Dataset · React
      </footer>
    </div>
  );
}