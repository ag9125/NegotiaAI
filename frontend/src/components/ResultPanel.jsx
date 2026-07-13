import { useStore } from "../store";
import { Download, Mail, RotateCw, Copy, CheckCheck } from "lucide-react";
import { useState } from "react";
import { API_BASE } from "../api";

export default function ResultPanel() {
  const { finalEmail, docxUrl, reset } = useStore();
  const [copied, setCopied] = useState(false);

  const copyEmail = async () => {
    await navigator.clipboard.writeText(finalEmail);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between bg-slate-900 rounded-xl p-4 border border-slate-800">
        <div>
          <h3 className="font-semibold text-lg">✨ Ready to Send</h3>
          <p className="text-sm text-slate-400">
            Copy the email and download the redlined contract
          </p>
        </div>
        <div className="flex gap-2">
           <a
    href={`${API_BASE}${docxUrl}`}
    className="flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold px-4 py-2 rounded-lg transition"
    download
  >
    <Download className="w-4 h-4" />
    Redlined .docx
  </a>
          <button
            onClick={reset}
            className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 px-4 py-2 rounded-lg text-slate-200 transition"
          >
            <RotateCw className="w-4 h-4" /> New Contract
          </button>
        </div>
      </div>

      <div className="bg-slate-900 rounded-xl p-5 border border-slate-800">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2 text-emerald-400">
            <Mail className="w-4 h-4" />
            <span className="font-semibold">Counter-Proposal Email</span>
          </div>
          <button
            onClick={copyEmail}
            className="flex items-center gap-1 text-xs bg-slate-800 hover:bg-slate-700 px-3 py-1.5 rounded-md text-slate-300 transition"
          >
            {copied ? (
              <>
                <CheckCheck className="w-3 h-3 text-emerald-400" /> Copied!
              </>
            ) : (
              <>
                <Copy className="w-3 h-3" /> Copy
              </>
            )}
          </button>
        </div>
        <textarea
          className="w-full bg-slate-950 rounded-lg p-4 text-sm text-slate-200 border border-slate-800 focus:border-emerald-500/50 focus:outline-none"
          style={{ minHeight: "500px", fontFamily: "ui-monospace, monospace" }}
          defaultValue={finalEmail}
        />
      </div>
    </div>
  );
}