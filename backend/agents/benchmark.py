import os
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from backend.utils.llm import get_llm, parse_json_response
from backend.prompts.templates import BENCHMARK_PROMPT
from backend.graph.state import ContractState

# Load once at module level
_embeddings = HuggingFaceEmbeddings(
    model_name=os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
)
_vector_store = FAISS.load_local(
    str(Path("data/faiss_index")),
    _embeddings,
    allow_dangerous_deserialization=True,
)

def benchmark_agent(state: ContractState) -> dict:
    """For each clause, retrieve similar CUAD clauses and assess deviation."""
    llm = get_llm(temperature=0.1)
    results = []
    for clause in state["clauses"]:
        similar = _vector_store.similarity_search(clause["text"], k=5)
        retrieved = "\n---\n".join([f"[{d.metadata.get('category')}] {d.page_content[:300]}" for d in similar])

        prompt = BENCHMARK_PROMPT.format(
            clause_type=clause["type"],
            clause_text=clause["text"],
            retrieved_clauses=retrieved,
        )
        response = llm.invoke(prompt)
        try:
            data = parse_json_response(response.content)
        except:
            data = {"industry_norm": "unknown", "deviation": "standard"}
        results.append({
            "clause_id": clause["id"],
            "industry_norm": data.get("industry_norm", ""),
            "deviation": data.get("deviation", "standard"),
            "similar_clauses": [d.page_content[:200] for d in similar[:3]],
        })
    return {
        "benchmarks": results,
        "agent_log": [f"✅ Benchmark: Analyzed {len(results)} clauses against CUAD"],
    }