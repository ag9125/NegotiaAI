from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import RISK_PROMPT
from backend.graph.state import ContractState

def risk_agent(state: ContractState) -> dict:
    """Score risk 1-10 for each clause."""
    llm = get_llm(temperature=0.2)
    results = []
    for clause in state["clauses"]:
        prompt = RISK_PROMPT.format(
            clause_type=clause["type"],
            clause_text=clause["text"],
        )
        response = llm.invoke(prompt)
        try:
            data = parse_json_response(response.content)
        except:
            data = {"risk_score": 5, "severity": "medium", "reasoning": "", "red_flags": []}
        results.append({
            "clause_id": clause["id"],
            "risk_score": int(data.get("risk_score", 5)),
            "severity": data.get("severity", "medium"),
            "reasoning": data.get("reasoning", ""),
            "red_flags": data.get("red_flags", []),
        })
    return {
        "risks": results,
        "agent_log": [f"✅ Risk: Scored {len(results)} clauses"],
    }