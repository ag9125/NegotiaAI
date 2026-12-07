from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import COUNTER_PROPOSAL_PROMPT
from backend.graph.state import ContractState

def counter_proposal_agent(state: ContractState) -> dict:
    """Draft counter-proposals for critical + important clauses."""
    llm = get_llm(temperature=0.3)

    strategy = state.get("strategy", {})
    target_ids = set(strategy.get("critical", []) + strategy.get("important", []))
    clauses_map = {c["id"]: c for c in state["clauses"]}
    negs = {n["clause_id"]: n for n in state.get("negotiabilities", [])}

    proposals = []
    for cid in target_ids:
        clause = clauses_map.get(cid)
        neg = negs.get(cid, {})
        if not clause or not neg.get("suggested_change"):
            continue
        prompt = COUNTER_PROPOSAL_PROMPT.format(
            clause_text=clause["text"],
            suggested_change=neg["suggested_change"],
            rationale=f"Priority: {neg.get('negotiation_priority')}",
        )
        response = llm.invoke(prompt)
        try:
            data = parse_json_response(response.content)
        except:
            data = {"proposed_text": neg["suggested_change"], "email_snippet": ""}
        proposals.append({
            "clause_id": cid,
            "original": clause["text"],
            "proposed": data.get("proposed_text", ""),
            "rationale": neg.get("suggested_change", ""),
            "email_snippet": data.get("email_snippet", ""),
            "approved": None,  # awaiting user HITL
        })
    return {
        "counter_proposals": proposals,
        "agent_log": [f"✅ Counter-Proposal: Drafted {len(proposals)} changes"],
    }