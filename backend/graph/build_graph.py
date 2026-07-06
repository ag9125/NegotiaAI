from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from backend.graph.state import ContractState
from backend.agents.extractor import extractor_agent
from backend.agents.benchmark import benchmark_agent
from backend.agents.risk import risk_agent
from backend.agents.negotiability import negotiability_agent
from backend.agents.strategist import strategist_agent
from backend.agents.counter_proposal import counter_proposal_agent
from backend.agents.opponent_simulator import opponent_simulator_agent
from backend.agents.email_drafter import email_drafter_agent

def human_review_node(state: ContractState) -> dict:
    """HITL: interrupt for user approval of each counter-proposal."""
    user_decisions = interrupt({
        "message": "Please review and approve/reject each counter-proposal.",
        "proposals": state["counter_proposals"],
    })
    # user_decisions expected: {clause_id: bool}
    updated = []
    for cp in state["counter_proposals"]:
        cp_copy = dict(cp)
        cp_copy["approved"] = user_decisions.get(str(cp["clause_id"]),
                                                 user_decisions.get(cp["clause_id"], True))
        updated.append(cp_copy)
    return {
        "counter_proposals": updated,
        "agent_log": [f"👤 HITL: User approved {sum(1 for c in updated if c['approved'])} proposals"],
    }

def build_contract_graph():
    graph = StateGraph(ContractState)

    graph.add_node("extractor", extractor_agent)
    graph.add_node("benchmark", benchmark_agent)
    graph.add_node("risk", risk_agent)
    graph.add_node("negotiability", negotiability_agent)
    graph.add_node("strategist", strategist_agent)
    graph.add_node("counter_proposal", counter_proposal_agent)
    graph.add_node("opponent_sim", opponent_simulator_agent)
    graph.add_node("human_review", human_review_node)
    graph.add_node("email_drafter", email_drafter_agent)

    # Sequential extraction first
    graph.add_edge(START, "extractor")
    # Parallel fan-out: benchmark + risk run simultaneously after extraction
    graph.add_edge("extractor", "benchmark")
    graph.add_edge("extractor", "risk")
    # Negotiability needs both benchmark + risk done
    graph.add_edge("benchmark", "negotiability")
    graph.add_edge("risk", "negotiability")
    # Sequential from here
    graph.add_edge("negotiability", "strategist")
    graph.add_edge("strategist", "counter_proposal")
    graph.add_edge("counter_proposal", "opponent_sim")
    graph.add_edge("opponent_sim", "human_review")
    graph.add_edge("human_review", "email_drafter")
    graph.add_edge("email_drafter", END)

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)