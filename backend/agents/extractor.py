from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import EXTRACTOR_PROMPT
from backend.graph.state import ContractState

def extractor_agent(state: ContractState) -> dict:
    """Extracts and classifies all clauses from the contract."""
    llm = get_llm(temperature=0.1)
    prompt = EXTRACTOR_PROMPT.format(contract_text=state["contract_text"])
    response = llm.invoke(prompt)
    data = parse_json_response(response.content)
    clauses = data.get("clauses", [])
    return {
        "clauses": clauses,
        "agent_log": [f"✅ Extractor: Found {len(clauses)} clauses"],
    }