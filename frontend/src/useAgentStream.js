import { useEffect, useRef } from "react";
import { useStore } from "./store";
import { WS_BASE } from "./api";

export function useAgentStream(sessionId) {
  const wsRef = useRef(null);
  const store = useStore();

  useEffect(() => {
    if (!sessionId) return;

    const ws = new WebSocket(`${WS_BASE}/ws/${sessionId}`);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("WebSocket connected");
      store.setStatus("analyzing");
    };

    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      console.log("Received:", msg);

      if (msg.type === "agent_update") {
        store.updateFromAgent(msg.node, msg.output);
      } else if (msg.type === "hitl_required") {
        store.setHitl(msg.counter_proposals, msg.opponent_predictions);
      } else if (msg.type === "complete") {
        store.setFinal(msg.final_email, msg.docx_url);
      } else if (msg.type === "error") {
        store.setError(msg.message);
      }
    };

    ws.onerror = (err) => {
      console.error("WebSocket error:", err);
      store.setError("Connection error");
    };

    ws.onclose = () => {
      console.log("WebSocket closed");
    };

    return () => ws.close();
  }, [sessionId]);

  const sendApprovals = (decisions) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({ type: "approvals", decisions })
      );
      store.setStatus("finalizing");
    }
  };

  return { sendApprovals };
}