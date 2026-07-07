"""
One-time script: Download CUAD dataset → chunk into clauses →
embed with sentence-transformers → save FAISS index.
Run: python -m backend.data.build_cuad_index
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from datasets import load_dataset
from langchain.schema import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

FAISS_DIR = Path("data/faiss_index")
FAISS_DIR.mkdir(parents=True, exist_ok=True)

# 41 CUAD clause categories mapped to simplified types
CLAUSE_CATEGORIES = [
    "Governing Law", "Termination For Convenience", "Non-Compete",
    "Exclusivity", "IP Ownership Assignment", "Indemnification",
    "Cap On Liability", "Warranty Duration", "Payment Terms",
    "Renewal Term", "Notice Period To Terminate Renewal",
    "Insurance", "Audit Rights", "Confidentiality",
    "Non-Solicit Of Employees", "Non-Solicit Of Customers",
    "Non-Disparagement", "License Grant", "Change Of Control",
    "Anti-Assignment", "Revenue/Profit Sharing", "Price Restrictions",
    "Minimum Commitment", "Volume Restriction", "IP Ownership Assignment",
    "Joint IP Ownership", "Source Code Escrow",
    "Post-Termination Services", "Third Party Beneficiary",
    "Uncapped Liability", "Liquidated Damages", "Effective Date",
    "Expiration Date", "Agreement Date", "Parties",
    "Document Name", "Most Favored Nation", "Competitive Restriction",
]

def load_cuad_clauses():
    """Load CUAD and yield labeled clauses."""
    print("📥 Downloading CUAD from HuggingFace...")
    ds = load_dataset(
    "theatticusproject/cuad-qa",
    split="train",
    trust_remote_code=True,
)
    print(f"✅ Loaded {len(ds)} rows")

    docs = []
    seen = set()
    for row in ds:
        question = row.get("question", "")
        answers = row.get("answers", {})
        answer_texts = answers.get("text", [])

        # Extract clause category from question
        category = None
        for cat in CLAUSE_CATEGORIES:
            if cat.lower() in question.lower():
                category = cat
                break
        if not category:
            continue

        for ans_text in answer_texts:
            ans_text = ans_text.strip()
            if len(ans_text) < 30 or ans_text in seen:
                continue
            seen.add(ans_text)
            docs.append(Document(
                page_content=ans_text,
                metadata={"category": category, "source": "CUAD"}
            ))
    print(f"✅ Extracted {len(docs)} unique labeled clauses")
    return docs

def build_index():
    docs = load_cuad_clauses()
    print("🧠 Loading embedding model...")
    embeddings = HuggingFaceEmbeddings(
        model_name=os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    )
    print("🔨 Building FAISS index (this takes 3-5 min)...")
    vector_store = FAISS.from_documents(docs, embeddings)
    vector_store.save_local(str(FAISS_DIR))
    print(f"✅ Saved FAISS index to {FAISS_DIR}")
    print(f"📊 Total vectors: {vector_store.index.ntotal}")

if __name__ == "__main__":
    build_index()