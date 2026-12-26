"""Checks that normal use of the app still works after a patch."""
from dataclasses import dataclass


@dataclass
class TestResult:
    name: str
    started: bool
    passed: bool
    reason: str = ""
    __test__ = False


def _fill(value, secrets):
    """Trusted tests may use real passwords through ${NAME}. Red's attacks never pass here."""
    if isinstance(value, str):
        for k, v in secrets.items():
            value = value.replace("${" + k + "}", v)
        return value
    if isinstance(value, dict):
        return {k: _fill(v, secrets) for k, v in value.items()}
    if isinstance(value, list):
        return [_fill(v, secrets) for v in value]
    return value


def _check(steps, responses):
    for i, (s, r) in enumerate(zip(steps, responses), 1):
        e = s.get("expect", {})
        if r["status"] not in e.get("status", [200]):
            return f"step {i} ({s.get('method', 'GET')} {s['path']}) returned HTTP {r['status']}, expected {e.get('status', [200])}"
        for t in e.get("contains", []):
            if t not in r["body"]:
                return f"step {i} ({s.get('method', 'GET')} {s['path']}) is missing the expected content"
        for t in e.get("not_contains", []):
            if t in r["body"]:
                return f"step {i} ({s.get('method', 'GET')} {s['path']}) shows content it must not show"
    return ""


def run_tests(sandbox, case, code, tests):
    scenarios = []
    for i, t in enumerate(tests):
        sec = case.new_secrets()
        scenarios.append({"id": str(i), "secrets": sec, "steps": _fill(t["steps"], sec)})
    raw = sandbox.run({**case.files, "app.py": code}, scenarios)["results"]
    out = []
    for t, sc, res in zip(tests, scenarios, raw):
        why = _check(sc["steps"], res["responses"]) if res["started"] else "app did not start: " + res["stderr"][-600:]
        out.append(TestResult(t["name"], res["started"], not why, why))
    return out
