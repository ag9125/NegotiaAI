import json
from backend.utils.llm import get_llm
from backend.prompts.templates import FINAL_EMAIL_PROMPT
from backend.graph.state import ContractState
from backend.utils.docx_generator import generate_redlined_docx

def email_drafter_agent(state: ContractState) -> dict:
    """After HITL approval, generate final email + redlined docx."""
    llm = get_llm(temperature=0.4)

    approved = [cp for cp in state.get("counter_proposals", []) if cp.get("approved")]
    if not approved:
        approved = state.get("counter_proposals", [])  # fallback: use all

    prompt = FINAL_EMAIL_PROMPT.format(
        approved_proposals=json.dumps([{
            "original": cp["original"][:200],
            "proposed": cp["proposed"],
            "snippet": cp["email_snippet"],
        } for cp in approved], indent=2)
    )
    response = llm.invoke(prompt)
    email_body = response.content

    docx_path = generate_redlined_docx(
        state["contract_text"],
        approved,
        state["session_id"],
    )
    return {
        "final_email": email_body,
        "redlined_docx_path": docx_path,
        "agent_log": [f"✅ Email: Drafted final email + docx at {docx_path}"],
    }