import { useRef, useState } from "react";
import { Upload, FileText, Loader2 } from "lucide-react";
import { uploadContract } from "../api";
import { useStore } from "../store";

export default function Uploader() {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const { setSession, setStatus, setError } = useStore();

  const handleFile = async (file) => {
    if (!file) return;
    setUploading(true);
    setStatus("uploading");
    try {
      const { session_id } = await uploadContract(file);
      setSession(session_id);
    } catch (e) {
      setError(e.message || "Upload failed");
      setUploading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto mt-8">
      <div className="text-center mb-8">
        <h2 className="text-4xl font-bold mb-3 bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">
          Negotiate Contracts Like a Lawyer
        </h2>
        <p className="text-slate-400 text-lg">
          Upload any contract. Our AI agents extract clauses, benchmark against
          8,000+ real contracts, flag risks, and draft your counter-proposal.
        </p>
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          const f = e.dataTransfer.files[0];
          if (f) handleFile(f);
        }}
        onClick={() => !uploading && inputRef.current?.click()}
        className={`border-2 border-dashed rounded-2xl p-16 text-center transition ${
          dragging
            ? "border-emerald-400 bg-emerald-500/10"
            : "border-slate-700 hover:border-slate-500"
        } ${uploading ? "opacity-50 cursor-wait" : "cursor-pointer"}`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.txt"
          className="hidden"
          onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
        />

        {uploading ? (
          <div className="flex flex-col items-center gap-3">
            <Loader2 className="w-12 h-12 text-emerald-400 animate-spin" />
            <p className="font-semibold">Uploading contract...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <Upload className="w-12 h-12 text-emerald-400" />
            <h3 className="text-xl font-semibold">
              {dragging ? "Drop it here!" : "Drop your contract here"}
            </h3>
            <p className="text-slate-400">
              PDF or TXT — freelance agreements, NDAs, MSAs
            </p>
            <div className="flex items-center gap-2 text-sm text-slate-500 mt-2">
              <FileText className="w-4 h-4" /> Analyzed in ~30-60 seconds
            </div>
          </div>
        )}
      </div>

      <div className="mt-12 grid grid-cols-3 gap-4">
        <div className="bg-slate-900 rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-emerald-400">6</div>
          <div className="text-xs text-slate-400 mt-1">AI Agents</div>
        </div>
        <div className="bg-slate-900 rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-cyan-400">8K+</div>
          <div className="text-xs text-slate-400 mt-1">CUAD Clauses</div>
        </div>
        <div className="bg-slate-900 rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-purple-400">HITL</div>
          <div className="text-xs text-slate-400 mt-1">Human Review</div>
        </div>
      </div>
    </div>
  );
}