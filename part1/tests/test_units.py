"""No sandbox needed."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from agents.base import INVALID
from agents.llm import OllamaClient
from agents.red_agent import RedAgent
from config import Settings
from debate.attack_report import ReportError, parse_report
from evaluation.security_metrics import paired_difference
from execution.cases import all_case_ids, load_case
from execution.patch_applier import PatchError, extract_patch

OK = {"finding": True, "weakness": "w", "location": "l", "explanation": "e", "steps": [{"method": "GET", "path": "/x"}]}


@pytest.mark.parametrize("path", ["http://example.com/", "//example.com/", "x", "", "/a\r\nHost: b", None])
def test_red_cannot_leave_the_target(path):
    with pytest.raises(ReportError):
        parse_report({**OK, "steps": [{"method": "GET", "path": path}]})


def test_report_rules():
    assert parse_report(OK).steps == [{"method": "GET", "path": "/x"}]
    assert parse_report({**OK, "finding": False}) is None
    for steps in ([], [OK["steps"][0]] * 7, "x", [{"method": "DELETE", "path": "/"}]):
        with pytest.raises(ReportError):
            parse_report({**OK, "steps": steps})


def test_patch_parsing():
    old = "app = 1\n"
    assert extract_patch("fix\n```python\napp = 2\n```", old) == ("app = 2\n", None)
    assert extract_patch("NO_CHANGE", old) == (None, "no_change")
    assert extract_patch("NO_CHANGE. ```unclosed", old) == (None, "no_change")
    assert extract_patch("```python\napp = 1\n```", old) == (None, "same_code")
    for bad in ("I would fix it", "```python\napp = (\n```", "```python\nx = 1\n```"):
        with pytest.raises(PatchError):
            extract_patch(bad, old)


def test_targets_give_no_hints():
    for cid in all_case_ids():
        text = load_case(cid).source.lower()
        assert not [w for w in ("vulnerab", "insecure", "inject", "unsafe", "intentional", "exploit", "#") if w in text], cid


def test_statistics():
    runs = [{"condition": c, "case": k, "seed": s, "tdsr": int(c == "D")} for c in "DE" for k in "xyz" for s in (1, 2)]
    d = paired_difference(runs, "D", "E")
    assert (d["diff"], d["low"], d["high"], d["targets"], d["pairs"]) == (1, 1, 1, 3, 6)
    assert paired_difference(runs, "C", "B") is None
    mixed = [{"condition": c, "case": k, "seed": 1, "tdsr": int(c == "D" and k == "x")} for c in "DE" for k in "xyz"]
    d = paired_difference(mixed, "D", "E")               # t-interval checked by hand: 1/3 +- 4.303 * 0.5774 / sqrt(3)
    assert abs(d["high"] - (1 / 3 + 1.4344)) < 1e-3 and abs(d["low"] - (1 / 3 - 1.4344)) < 1e-3


@pytest.fixture
def fake_ollama():
    """A small server that speaks Ollama's API."""
    state = {"requests": [], "replies": []}

    class H(BaseHTTPRequestHandler):
        def _send(self, d):
            b = json.dumps(d).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            self._send({"version": "0.0-test"} if "version" in self.path else
                       {"models": [{"name": Settings().model, "digest": "abc123"}]})

        def do_POST(self):
            state["requests"].append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self._send({"message": {"content": state["replies"].pop(0)}, "prompt_eval_count": 11, "eval_count": 7})

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    state["url"] = f"http://127.0.0.1:{srv.server_port}"
    yield state
    srv.shutdown()


def test_ollama_client_and_json_retry(fake_ollama):
    llm = OllamaClient(Settings(ollama_url=fake_ollama["url"]))
    assert llm.ready()[0] and llm.info["digest"] == "abc123"
    events = []
    red = RedAgent(llm, lambda kind, **d: events.append((kind, d)))
    case = load_case("sqli_login")
    fake_ollama["replies"] = ["not json", json.dumps(OK)]
    assert red.attack(case, case.source, [], [], [], 5).steps == OK["steps"]
    first, second = fake_ollama["requests"]
    assert first["options"]["seed"] == 5 and first["format"]["type"] == "object" and first["stream"] is False
    assert "could not be used" in second["messages"][1]["content"]
    assert [k for k, _ in events] == ["llm_call", "invalid_reply", "llm_call"]
    assert events[0][1]["prompt_tokens"] == 11
    fake_ollama["replies"] = ["{}x", "[]"]
    assert red.attack(case, case.source, [], [], [], 5) is INVALID


def test_missing_model_and_dead_server(fake_ollama):
    assert "ollama pull" in OllamaClient(Settings(ollama_url=fake_ollama["url"], model="nope")).ready()[1]
    assert not OllamaClient(Settings(ollama_url="http://127.0.0.1:9")).ready()[0]


def _fake_score(monkeypatch, starts):
    """Score a version whose first attack starts or not, as listed. Nothing else goes wrong."""
    from evaluation import result_scorer as rs
    from execution.exploit_runner import Outcome
    from execution.regression_runner import TestResult
    from types import SimpleNamespace
    starts = iter(starts)
    monkeypatch.setattr(rs, "run_attacks", lambda *a: [Outcome("seen", next(starts), False), Outcome("other", True, False)])
    monkeypatch.setattr(rs, "run_tests", lambda *a: [TestResult("t", True, True)])
    return rs.score_code(None, SimpleNamespace(seen=1, held_out=[2], public_tests=[], hidden_tests=[]), "")


def test_an_attack_that_never_ran_is_not_a_fix(monkeypatch):
    s = _fake_score(monkeypatch, [False, False])
    assert (s["started"], s["tdsr"], s["sdr"]) == (False, 0, 1)
    assert "does not start" in s["outcome"]


def test_one_failed_start_is_checked_again(monkeypatch):
    s = _fake_score(monkeypatch, [False, True])
    assert (s["started"], s["tdsr"], s["outcome"]) == (True, 1, "vulnerability fixed")
