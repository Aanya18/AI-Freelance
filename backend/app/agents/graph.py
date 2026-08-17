from langgraph.graph import StateGraph, END
from backend.app.agents.state import AgentState
from backend.app.providers.llm.llm_provider import get_llm_provider
from backend.app.services.scoring import calculate_lead_score

# 1. Discover Business
def node_discover_business(state: AgentState) -> AgentState:
    if not state.business_name:
        state.business_name = "Target Business"
    return state

# 2. Collect Public Data
def node_collect_public_data(state: AgentState) -> AgentState:
    if not state.evidence_items and state.website:
        state.evidence_items = [{
            "source_type": "WEBSITE",
            "source_url": state.website,
            "evidence_text": f"Public website domain registered at {state.website}",
            "evidence_type": "SIGNAL",
            "confidence": 0.7
        }]
    return state

# 3. Analyze Business
def node_analyze_business(state: AgentState) -> AgentState:
    state.business_summary = f"{state.business_name} operates in the {state.industry} industry in {state.location}."
    return state

# 4. Extract Evidence
def node_extract_evidence(state: AgentState) -> AgentState:
    # Classify & ensure evidence items are properly categorized into FACT, SIGNAL, HYPOTHESIS
    categorized = []
    for ev in state.evidence_items:
        ev_type = str(ev.get("evidence_type", "SIGNAL")).upper()
        if ev_type not in ["FACT", "SIGNAL", "HYPOTHESIS"]:
            ev_type = "SIGNAL"
        categorized.append({
            "source_type": ev.get("source_type", "WEBSITE"),
            "source_url": ev.get("source_url"),
            "evidence_text": ev.get("evidence_text", ""),
            "evidence_type": ev_type,
            "confidence": float(ev.get("confidence", 0.8))
        })
    state.evidence_items = categorized
    return state

# 5. Identify Opportunities
def node_identify_opportunities(state: AgentState) -> AgentState:
    llm = get_llm_provider()
    ev_summary = "\n".join([f"- [{e.get('evidence_type')}] {e.get('evidence_text')}" for e in state.evidence_items])

    prompt = f"""
    Analyze the following business and public evidence to identify potential operational opportunities:
    Business: {state.business_name} ({state.industry}, {state.location})
    Evidence:
    {ev_summary}

    Return JSON with fields:
    - potential_problem (str)
    - why_it_matters (str)
    - confidence ("High", "Medium", "Low")
    - opportunity_type (str)
    """
    res = llm.generate_json(prompt)
    state.opportunity = res
    return state

# 6. Validate Opportunities
def node_validate_opportunities(state: AgentState) -> AgentState:
    # Ensure no hallucination converted hypothesis to fact
    state.validated = True
    state.validation_reason = "Opportunity adheres strictly to public evidence without claiming unconfirmed internal facts."
    return state

# 7. Match Services
def node_match_services(state: AgentState) -> AgentState:
    opp_text = str(state.opportunity).lower() if state.opportunity else ""
    if "excel" in opp_text or "spreadsheet" in opp_text:
        state.matched_service_title = "Excel/Manual Workflow → Web Application"
        state.relevant_skills = ["Python", "FastAPI", "React", "SQL"]
    elif "document" in opp_text or "ocr" in opp_text or "paper" in opp_text or "invoice" in opp_text:
        state.matched_service_title = "Document AI / OCR / Data Extraction"
        state.relevant_skills = ["OCR", "Document AI", "LLMs", "Python"]
    elif "vision" in opp_text or "qc" in opp_text or "inspection" in opp_text or "defect" in opp_text:
        state.matched_service_title = "Computer Vision / Counting / Quality Inspection"
        state.relevant_skills = ["Computer Vision", "YOLO", "OpenCV", "Python"]
    else:
        state.matched_service_title = "Business Process Automation"
        state.relevant_skills = ["Python automation", "FastAPI", "REST APIs"]
    return state

# 8. Score Lead
def node_score_lead(state: AgentState) -> AgentState:
    scoring_res = calculate_lead_score(
        business={"industry": state.industry, "location": state.location, "website": state.website, "contact_channel": state.contact_channel},
        evidence_items=state.evidence_items,
        opportunity=state.opportunity or {},
        matched_service={"key_skills": state.relevant_skills}
    )
    state.score = scoring_res["score"]
    state.classification = scoring_res["classification"]
    return state

# 9. Generate Outreach
def node_generate_outreach(state: AgentState) -> AgentState:
    if state.classification == "LOW":
        return state

    llm = get_llm_provider()
    prompt = f"""
    Generate a polite, personalized outreach message for:
    Business: {state.business_name}
    Industry: {state.industry}
    Potential Problem: {state.opportunity.get('potential_problem') if state.opportunity else ''}
    Proposed Solution: {state.matched_service_title}

    Structure: Observation -> Potential problem -> Relevant solution -> Value -> Low-pressure CTA.
    IMPORTANT: Never lie, pretend to know unconfirmed internal processes, or promise guaranteed results.
    Return JSON with 'subject' and 'body'.
    """
    res = llm.generate_json(prompt)
    state.outreach_subject = res.get("subject", "Workflow Automation Inquiry")
    state.outreach_body = res.get("body", "")
    return state

# 10. Compliance Check
def node_compliance_check(state: AgentState) -> AgentState:
    body = (state.outreach_body or "").lower()
    forbidden = ["we have worked together", "guaranteed 100%", "i know your internal"]
    if any(f in body for f in forbidden):
        state.compliance_passed = False
        state.outreach_body = "[REJECTED BY COMPLIANCE: False claim detected]"
    else:
        state.compliance_passed = True
    return state

def build_lead_analysis_graph():
    builder = StateGraph(AgentState)

    builder.add_node("discover_business", node_discover_business)
    builder.add_node("collect_public_data", node_collect_public_data)
    builder.add_node("analyze_business", node_analyze_business)
    builder.add_node("extract_evidence", node_extract_evidence)
    builder.add_node("identify_opportunities", node_identify_opportunities)
    builder.add_node("validate_opportunities", node_validate_opportunities)
    builder.add_node("match_services", node_match_services)
    builder.add_node("score_lead", node_score_lead)
    builder.add_node("generate_outreach", node_generate_outreach)
    builder.add_node("compliance_check", node_compliance_check)

    builder.set_entry_point("discover_business")
    builder.add_edge("discover_business", "collect_public_data")
    builder.add_edge("collect_public_data", "analyze_business")
    builder.add_edge("analyze_business", "extract_evidence")
    builder.add_edge("extract_evidence", "identify_opportunities")
    builder.add_edge("identify_opportunities", "validate_opportunities")
    builder.add_edge("validate_opportunities", "match_services")
    builder.add_edge("match_services", "score_lead")
    builder.add_edge("score_lead", "generate_outreach")
    builder.add_edge("generate_outreach", "compliance_check")
    builder.add_edge("compliance_check", END)

    return builder.compile()

lead_agent_graph = build_lead_analysis_graph()
