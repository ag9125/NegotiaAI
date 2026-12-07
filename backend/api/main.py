import uuid
import asyncio
import aiofiles
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command

from backend.graph.build_graph import build_contract_graph
from backend.utils.pdf_reader import extract_text_from_pdf
from backend.api.websocket_manager import manager

app = FastAPI(title="ContractLens API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

graph_app = build_contract_graph()
sessions = {}


@app.post("/api/analyze")
async def analyze_contract(file: UploadFile = File(...)):
    session_id = str(uuid.uuid4())[:8]
    file_path = UPLOAD_DIR / f"{session_id}_{file.filename}"
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(await file.read())
    if file.filename.endswith(".pdf"):
        contract_text = extract_text_from_pdf(str(file_path))
    else:
        contract_text = file_path.read_text()
    sessions[session_id] = {"contract_text": contract_text, "status": "queued"}
    return {"session_id": session_id, "preview": contract_text[:500]}


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(ws: WebSocket, session_id: str):
    await manager.connect(session_id, ws)
    try:
        session = sessions.get(session_id)
        if not session:
            await ws.send_json({"type": "error", "message": "Invalid session"})
            return

        config = {"configurable": {"thread_id": session_id}}
        initial = {
            "contract_text": session["contract_text"],
            "session_id": session_id,
            "clauses": [], "benchmarks": [], "risks": [],
            "negotiabilities": [], "counter_proposals": [],
            "opponent_predictions": [], "agent_log": [],
        }

        # ---- PHASE 1: run graph until it hits interrupt() ----
        for chunk in graph_app.stream(initial, config=config):
            for node, output in chunk.items():
                # Skip the special interrupt marker chunk
                if node == "__interrupt__":
                    continue
                safe_output = _serialize(output)
                await manager.send(session_id, {
                    "type": "agent_update",
                    "node": node,
                    "output": safe_output,
                })
                await asyncio.sleep(0.05)

        # ---- PHASE 2: after interrupt, send HITL payload ----
        state = graph_app.get_state(config)
        await manager.send(session_id, {
            "type": "hitl_required",
            "counter_proposals": _serialize(state.values.get("counter_proposals", [])),
            "opponent_predictions": _serialize(state.values.get("opponent_predictions", [])),
        })

        # ---- PHASE 3: wait for approvals, then resume ----
        while True:
            data = await ws.receive_json()
            if data.get("type") == "approvals":
                decisions = data.get("decisions", {})
                for chunk in graph_app.stream(Command(resume=decisions), config=config):
                    for node, output in chunk.items():
                # phle interrupt call kiya usme msg pass kr skte hai jo frontent pe bhjena hai like user_d = interrupt({})
                # phir jb frontedn se reponse aaya to phir invoke call kiya with Command(resume = {user_d:ans_aaya})
                # ab ye interrupt ke baad wala kaam krega    
                        safe_output = _serialize(output)
                        await manager.send(session_id, {
                            "type": "agent_update",
                            "node": node,
                            "output": safe_output,
                        })
                        await asyncio.sleep(0.05)
                final = graph_app.get_state(config).values
                await manager.send(session_id, {
                    "type": "complete",
                    "final_email": final.get("final_email", ""),
                    "docx_url": f"/api/download/{session_id}",
                })
                break
    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        try:
            await manager.send(session_id, {"type": "error", "message": str(e)})
        except Exception:
            pass


@app.get("/api/download/{session_id}")
def download_docx(session_id: str):
    path = Path(f"data/outputs/redlined_{session_id}.docx")
    if not path.exists():
        raise HTTPException(404)
    return FileResponse(str(path), filename=f"redlined_{session_id}.docx")


def _serialize(obj):
    """Recursively convert any object to JSON-safe primitives."""
    # Primitives
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    # Dict
    if isinstance(obj, dict):
        return {str(k): _serialize(v) for k, v in obj.items()}
    # List / Tuple / Set
    if isinstance(obj, (list, tuple, set)):
        return [_serialize(x) for x in obj]
    # LangGraph Interrupt object (or any object with `.value` attribute)
    if hasattr(obj, "value") and hasattr(obj, "ns"):
        return {"__interrupt__": True, "value": _serialize(obj.value)}
    # Pydantic models
    if hasattr(obj, "model_dump"):
        return _serialize(obj.model_dump())
    if hasattr(obj, "dict"):
        try:
            return _serialize(obj.dict())
        except Exception:
            pass
    # Objects with __dict__
    if hasattr(obj, "__dict__"):
        return _serialize(vars(obj))
    # Fallback
    return str(obj)


@app.get("/")
def health():
    return {"status": "ContractLens API online"}