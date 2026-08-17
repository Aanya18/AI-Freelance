from typing import Dict, Any, List

def calculate_lead_score(
    business: Dict[str, Any],
    evidence_items: List[Dict[str, Any]],
    opportunity: Dict[str, Any],
    matched_service: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Scores lead from 0 to 100 based on deterministic rules:
    - Business relevance & location clarity (20 points)
    - Evidence quality: FACT (20 pts), SIGNAL (10 pts), HYPOTHESIS (5 pts)
    - Opportunity confidence: High (25 pts), Medium (15 pts), Low (5 pts)
    - Technical fit: Matching key skills (20 points)
    - Contactability: Website/email available (15 points)
    """
    score = 0.0

    # 1. Business Relevance
    if business.get("industry") and business.get("location"):
        score += 20.0

    # 2. Evidence Quality
    fact_count = sum(1 for e in evidence_items if e.get("evidence_type") == "FACT")
    signal_count = sum(1 for e in evidence_items if e.get("evidence_type") == "SIGNAL")

    if fact_count > 0:
        score += 20.0
    elif signal_count > 0:
        score += 12.0
    else:
        score += 5.0

    # 3. Opportunity Confidence
    conf = opportunity.get("confidence", "Medium").capitalize()
    if conf == "High":
        score += 25.0
    elif conf == "Medium":
        score += 15.0
    else:
        score += 5.0

    # 4. Technical Fit
    if matched_service and matched_service.get("key_skills"):
        score += 20.0
    else:
        score += 10.0

    # 5. Contactability
    if business.get("contact_channel") or business.get("website"):
        score += 15.0
    else:
        score += 5.0

    # Cap at 100
    final_score = min(100.0, score)

    if final_score >= 85.0:
        classification = "HIGH"
    elif final_score >= 70.0:
        classification = "MEDIUM"
    else:
        classification = "LOW"

    return {
        "score": final_score,
        "classification": classification
    }
