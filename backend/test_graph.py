"""Quick CLI test of the full pipeline."""
import json
from pathlib import Path
from backend.graph.build_graph import build_contract_graph

def main():
    contract = Path("data/sample_contracts/freelance_msa.txt").read_text()
    app = build_contract_graph()
    config = {"configurable": {"thread_id": "test-1"}}

    initial = {
        "contract_text": contract,
        "session_id": "test-1",
        "clauses": [],
        "benchmarks": [],
        "risks": [],
        "negotiabilities": [],
        "counter_proposals": [],
        "opponent_predictions": [],
        "agent_log": [],
    }

    # Run until HITL interrupt
    print("🚀 Running graph up to human review...")
    for chunk in app.stream(initial, config=config):
        for node, output in chunk.items():
            print(f"\n[{node}]")
            if "agent_log" in output:
                for log in output["agent_log"]:
                    print(f"  {log}")

    # Simulate user approving all
    print("\n👤 Simulating user approving all proposals...")
    state = app.get_state(config)
    proposals = state.values.get("counter_proposals", [])
    decisions = {str(p["clause_id"]): True for p in proposals}

    from langgraph.types import Command
    for chunk in app.stream(Command(resume=decisions), config=config):
        for node, output in chunk.items():
            print(f"\n[{node}]")
            if "agent_log" in output:
                for log in output["agent_log"]:
                    print(f"  {log}")

    final_state = app.get_state(config).values
    print("\n" + "="*60)
    print("📧 FINAL EMAIL:")
    print("="*60)
    print(final_state.get("final_email", ""))
    print(f"\n📄 Redlined docx: {final_state.get('redlined_docx_path')}")

if __name__ == "__main__":
    main()