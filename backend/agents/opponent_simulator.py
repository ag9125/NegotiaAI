from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import OPPONENT_SIMULATOR_PROMPT
from backend.graph.state import ContractState

def opponent_simulator_agent(state: ContractState) -> dict:
    """Role-play as the other party to predict their responses."""
    llm = get_llm(temperature=0.5)  # Higher temp for creative role-play

    predictions = []
    for cp in state.get("counter_proposals", []):
        prompt = OPPONENT_SIMULATOR_PROMPT.format(
            original_clause=cp["original"],
            proposed_change=cp["proposed"],
            rationale=cp["rationale"],
        )
        response = llm.invoke(prompt)
        try:
            data = parse_json_response(response.content)
        except:
            data = {"likely_response": "counter", "predicted_counter": "", "fallback_position": ""}
        predictions.append({
            "clause_id": cp["clause_id"],
            "likely_response": data.get("likely_response", "counter"),
            "predicted_counter": data.get("predicted_counter", ""),
            "fallback_position": data.get("fallback_position", ""),
        })
    return {
        "opponent_predictions": predictions,
        "agent_log": [f"✅ Opponent Sim: Simulated {len(predictions)} responses"],
    }