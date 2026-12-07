import json
from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import STRATEGIST_PROMPT
from backend.graph.state import ContractState

def strategist_agent(state: ContractState) -> dict:
    """Merge all analyses into prioritized strategy."""
    llm = get_llm(temperature=0.1)

    risks = {r["clause_id"]: r for r in state.get("risks", [])}
    benches = {b["clause_id"]: b for b in state.get("benchmarks", [])}
    negs = {n["clause_id"]: n for n in state.get("negotiabilities", [])}

    analyzed = []
    for clause in state["clauses"]:
        analyzed.append({
            "id": clause["id"],
            "type": clause["type"],
            "risk_score": risks.get(clause["id"], {}).get("risk_score", 5),
            "deviation": benches.get(clause["id"], {}).get("deviation", "standard"),
            "priority": negs.get(clause["id"], {}).get("negotiation_priority", "optional"),
            "is_negotiable": negs.get(clause["id"], {}).get("is_negotiable", False),
        })

    prompt = STRATEGIST_PROMPT.format(analyzed_clauses=json.dumps(analyzed, indent=2))
    response = llm.invoke(prompt)
    try:
        strategy = parse_json_response(response.content)
    except:
        strategy = {"critical": [], "important": [], "acceptable": []}
    return {
        "strategy": strategy,
        "agent_log": [f"✅ Strategist: {len(strategy.get('critical', []))} critical, {len(strategy.get('important', []))} important"],
    }