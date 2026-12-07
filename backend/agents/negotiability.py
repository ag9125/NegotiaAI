from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import NEGOTIABILITY_PROMPT
from backend.graph.state import ContractState

def negotiability_agent(state: ContractState) -> dict:
    """Determine which clauses are worth negotiating."""
    llm = get_llm(temperature=0.2)

    # Build lookup maps
    risks = {r["clause_id"]: r for r in state.get("risks", [])}
    benchmarks = {b["clause_id"]: b for b in state.get("benchmarks", [])}

    results = []
    for clause in state["clauses"]:
        risk = risks.get(clause["id"], {})
        bench = benchmarks.get(clause["id"], {})
        prompt = NEGOTIABILITY_PROMPT.format(
            clause_type=clause["type"],
            clause_text=clause["text"],
            risk_score=risk.get("risk_score", 5),
            deviation=bench.get("deviation", "standard"),
        )
        response = llm.invoke(prompt)
        try:
            data = parse_json_response(response.content)
        except:
            data = {"is_negotiable": False, "negotiation_priority": "optional", "suggested_change": ""}
        results.append({
            "clause_id": clause["id"],
            "is_negotiable": bool(data.get("is_negotiable", False)),
            "negotiation_priority": data.get("negotiation_priority", "optional"),
            "suggested_change": data.get("suggested_change", ""),
        })
    return {
        "negotiabilities": results,
        "agent_log": [f"✅ Negotiability: Assessed {len(results)} clauses"],
    }