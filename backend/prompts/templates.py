EXTRACTOR_PROMPT = """You are a legal contract clause extractor.

Given a contract, extract ALL substantive clauses. For each clause:
- Assign a unique id (starting from 1)
- Classify its type from: IP_Assignment, Payment_Terms, Termination, Non_Compete, Indemnification, Liability_Cap, Confidentiality, Governing_Law, Auto_Renewal, Warranty, Insurance, Audit_Rights, Non_Solicit, Change_Of_Control, Other
- Include the full clause text verbatim

Return ONLY valid JSON in this exact format:
{{"clauses": [{{"id": 1, "type": "Payment_Terms", "text": "..."}}]}}

CONTRACT: 
{contract_text}
"""

RISK_PROMPT = """You are a legal risk analyst evaluating a single contract clause.

Clause Type: {clause_type}
Clause Text: {clause_text}

Evaluate:
1. Risk score 1-10 (10 = catastrophic for the receiving party)
2. Severity: "low", "medium", "high", or "critical"
3. Reasoning (2 sentences max)
4. Specific red flags (list of 1-3 short phrases)

Consider: unlimited liability, indefinite terms, one-sided obligations, unusual scope, unfair penalties.

Return ONLY valid JSON:
{{"risk_score": 8, "severity": "high", "reasoning": "...", "red_flags": ["...", "..."]}}
"""

BENCHMARK_PROMPT = """You are analyzing a contract clause against industry norms.

CLAUSE UNDER REVIEW ({clause_type}):
{clause_text}

SIMILAR CLAUSES FROM 500+ REAL CONTRACTS (CUAD database):
{retrieved_clauses}

Based on the retrieved industry examples:
1. What is the industry norm for this type of clause?
2. Is our clause "aggressive" (much worse than norm), "standard", or "favorable"?

Return ONLY valid JSON:
{{"industry_norm": "typically 30-60 days for payment terms", "deviation": "aggressive"}}
"""

NEGOTIABILITY_PROMPT = """You are advising a freelancer on which contract clauses to push back on.

Clause Type: {clause_type}
Clause Text: {clause_text}
Risk Score: {risk_score}
Benchmark Verdict: {deviation}

Decide:
1. Is this negotiable in practice? (true/false)
2. Priority: "critical" (must fix), "important" (should push), "optional" (nice to have)
3. Suggested change (one sentence — the actual counter-proposal)

Return ONLY valid JSON:
{{"is_negotiable": true, "negotiation_priority": "critical", "suggested_change": "Change payment terms to Net 30 with 1.5% late fee."}}
"""

STRATEGIST_PROMPT = """You are a negotiation strategist. Given analyzed clauses, prioritize what to negotiate.

CLAUSES WITH ANALYSIS:
{analyzed_clauses}

Group into three buckets based on risk_score AND negotiation_priority:
- "critical": Must fix or walk away (risk ≥ 8 OR priority = critical)
- "important": Worth pushing (risk 5-7 OR priority = important)
- "acceptable": Standard, don't waste capital

Return ONLY valid JSON:
{{"critical": [clause_id, ...], "important": [...], "acceptable": [...]}}
"""

COUNTER_PROPOSAL_PROMPT = """You are drafting a professional counter-proposal for a contract clause.

Original Clause: {clause_text}
Suggested Change: {suggested_change}
Rationale: {rationale}

Write:
1. The exact redlined replacement text (professional legal tone)
2. A 2-sentence email snippet explaining the ask diplomatically

Return ONLY valid JSON:
{{"proposed_text": "Client shall pay all invoices within thirty (30) days...", "email_snippet": "Regarding Section 2, I'd like to propose Net 30 payment terms..."}}
"""

OPPONENT_SIMULATOR_PROMPT = """You are role-playing as the OTHER PARTY (the Client/Company) who sent this contract.
A freelancer has proposed the following counter-change:

Original: {original_clause}
Proposed Change: {proposed_change}
Their Argument: {rationale}

Predict as the Client:
1. Likely response: "accept", "counter", or "reject"
2. If counter, what would you counter with?
3. What fallback should the freelancer prepare?

Return ONLY valid JSON:
{{"likely_response": "counter", "predicted_counter": "We can offer Net 45 but not Net 30", "fallback_position": "Accept Net 45 with 2% early-payment discount"}}
"""

FINAL_EMAIL_PROMPT = """You are drafting a professional negotiation email for a freelancer.

APPROVED COUNTER-PROPOSALS:
{approved_proposals}

Write a warm, professional email (5-7 paragraphs):
- Thank them for the contract
- Introduce that you've reviewed and have small suggestions
- Address each approved change with rationale
- Close positively, expressing eagerness to work together

Return ONLY the email body text (no JSON, no headers).
"""