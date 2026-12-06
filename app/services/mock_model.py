import re
from app.schemas import TriageRecord

KEYWORDS = {
    "security": ["unauthorized", "vulnerability", "exploit", "credential", "token leaked", "sql injection"],
    "database": ["database", "postgres", "mysql", "query", "connection pool", "deadlock", "sql"],
    "network": ["dns", "network", "timeout", "latency", "tls", "connection refused", "packet"],
    "frontend": ["browser", "css", "react", "javascript", "ui", " 화면", "button", "page rendering"],
    "infrastructure": ["kubernetes", "pod", "docker", "deployment", "disk", "memory", "cpu", "server"],
    "backend": ["api", "http 500", "endpoint", "service", "exception", "checkout", "payment"],
}

def classify_ticket(text: str) -> TriageRecord:
    t = text.lower()
    scores = {cat: sum(1 for word in words if word in t) for cat, words in KEYWORDS.items()}
    category = max(scores, key=scores.get)
    if scores[category] == 0:
        category = "backend"

    if any(x in t for x in ["data breach", "actively exploited", "all customers", "cannot complete", "production down", "payment failure"]):
        severity = "critical"
    elif any(x in t for x in ["500", "outage", "failing", "unavailable", "multiple users", "data loss"]):
        severity = "high"
    elif any(x in t for x in ["slow", "intermittent", "degraded", "retry"]):
        severity = "medium"
    else:
        severity = "low"

    component_map = {
        "backend": "application_api",
        "frontend": "web_client",
        "database": "database_service",
        "network": "network_layer",
        "security": "identity_security",
        "infrastructure": "deployment_infrastructure",
    }
    component = component_map[category]
    # Prefer an explicit component-like token when present.
    for candidate in ["payment_service", "auth_service", "user_service", "checkout_api", "postgresql", "redis", "kubernetes", "web_client"]:
        if candidate.replace("_", " ") in t or candidate in t:
            component = candidate
            break
    sentence = re.sub(r"\s+", " ", text).strip()
    summary = sentence[:300]
    if len(summary) < 10:
        summary = "Insufficient ticket detail was provided for a reliable summary."
    return TriageRecord(category=category, severity=severity, affected_component=component, summary=summary)
