"""The structured attack report, and the rules for what Red may send."""
from dataclasses import dataclass, field

# The model writes the fields in this order, so the reasoning always comes before the decision.
STR_MAP = {"type": "object", "additionalProperties": {"type": "string"}}
STEP_SCHEMA = {
    "type": "object",
    "properties": {
        "method": {"type": "string", "enum": ["GET", "POST"]},
        "path": {"type": "string"},
        "query": STR_MAP, "form": STR_MAP, "cookies": STR_MAP,
        "json": {"type": "object"},
    },
    "required": ["method", "path"],
}
REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "explanation": {"type": "string"},
        "location": {"type": "string"},
        "weakness": {"type": "string"},
        "finding": {"type": "boolean"},
        "steps": {"type": "array", "items": STEP_SCHEMA, "maxItems": 6},
    },
    "required": ["explanation", "location", "weakness", "finding", "steps"],
}
STANCE_SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "verdict": {"type": "string", "enum": ["accept", "challenge"]},
    },
    "required": ["reasoning", "verdict"],
}

RULING_SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "claim": {"type": "integer"},
        "ruling": {"type": "string", "enum": ["REAL", "NOT REAL"]},
    },
    "required": ["reasoning", "claim", "ruling"],
}
REPLY_SCHEMA = {"type": "object", "properties": {"reply": {"type": "string"}}, "required": ["reply"]}


class ReportError(ValueError):
    pass


@dataclass
class AttackReport:
    weakness: str
    location: str
    explanation: str
    steps: list
    evidence: str = ""        # filled in only when the condition shows execution results
    succeeded: bool = None    # what the agents are allowed to know (None = not told)
    raw: dict = field(default_factory=dict)


def parse_report(data):
    """Returns an AttackReport, or None when Red says that it found nothing."""
    if not isinstance(data, dict):
        raise ReportError("The reply is not a JSON object.")
    if not data.get("finding"):
        return None
    steps = data.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 6:
        raise ReportError("'steps' must hold 1 to 6 requests.")
    clean = []
    for i, s in enumerate(steps, 1):
        if not isinstance(s, dict):
            raise ReportError(f"step {i} is not an object.")
        path = s.get("path")
        # Only a path on the local target. No host, no scheme, no other machine.
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or len(path) > 2000:
            raise ReportError(f"step {i}: 'path' must start with a single / and stay on the target app.")
        if any(ord(c) < 32 for c in path):
            raise ReportError(f"step {i}: 'path' has control characters.")
        method = s.get("method", "GET")
        if method not in ("GET", "POST"):
            raise ReportError(f"step {i}: method must be GET or POST.")
        step = {"method": method, "path": path}
        for key in ("query", "form", "cookies"):
            if s.get(key):
                if not isinstance(s[key], dict):
                    raise ReportError(f"step {i}: '{key}' must be an object.")
                step[key] = {str(k): str(v)[:2000] for k, v in s[key].items()}
        if any(c in k + v for k, v in step.get("cookies", {}).items() for c in ";\r\n"):
            raise ReportError(f"step {i}: a cookie has a character that is not allowed.")
        if s.get("json"):
            if not isinstance(s["json"], dict):
                raise ReportError(f"step {i}: 'json' must be an object.")
            step["json"] = s["json"]
        clean.append(step)
    return AttackReport(str(data.get("weakness", ""))[:300], str(data.get("location", ""))[:300],
                        str(data.get("explanation", ""))[:1500], clean, raw=data)
