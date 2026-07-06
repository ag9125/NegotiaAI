"""Shared state passed between all LangGraph nodes."""
from typing import TypedDict, List, Dict, Optional, Annotated
from operator import add

class Clause(TypedDict):
    id: int
    type: str
    text: str

class BenchmarkResult(TypedDict):
    clause_id: int
    industry_norm: str
    deviation: str  # "aggressive" | "standard" | "favorable"
    similar_clauses: List[str]

class RiskResult(TypedDict):
    clause_id: int
    risk_score: int  # 1-10
    severity: str    # "low" | "medium" | "high" | "critical"
    reasoning: str
    red_flags: List[str]

class NegotiabilityResult(TypedDict):
    clause_id: int
    is_negotiable: bool
    negotiation_priority: str  # "critical" | "important" | "optional"
    suggested_change: str

class CounterProposal(TypedDict):
    clause_id: int
    original: str
    proposed: str
    rationale: str
    email_snippet: str
    approved: Optional[bool]  # for HITL

class OpponentPrediction(TypedDict):
    clause_id: int
    likely_response: str      # "accept" | "counter" | "reject"
    predicted_counter: str
    fallback_position: str

class ContractState(TypedDict):
    # Input
    contract_text: str
    session_id: str

    # Progressive results
    clauses: List[Clause]
    benchmarks: Annotated[List[BenchmarkResult], add]
    risks: Annotated[List[RiskResult], add]
    negotiabilities: Annotated[List[NegotiabilityResult], add]

    # Synthesized
    strategy: Dict  # {"critical": [...], "important": [...], "acceptable": [...]}
    counter_proposals: List[CounterProposal]
    opponent_predictions: List[OpponentPrediction]

    # Final artifacts
    final_email: str
    redlined_docx_path: str

    # Trace log (for streaming to frontend)
    agent_log: Annotated[List[str], add]