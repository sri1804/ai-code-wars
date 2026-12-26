"""Needs a sandbox. Hostile patches must be contained and scored correctly."""
import pytest

from agents.scripted import ScriptedClient
from config import CONDITIONS, Settings
from debate.debate_controller import Match
from evaluation.result_scorer import score_code
from evaluation.self_check import check_case
from execution.cases import all_case_ids, load_case

APP = "from flask import Flask\napp = Flask(__name__)\n"


@pytest.mark.parametrize("cid", all_case_ids())
def test_referee_is_right(sandbox, cid):
    assert check_case(sandbox, load_case(cid)) == []


@pytest.mark.parametrize("name,code", [
    ("exits", APP + "raise SystemExit\n"),
    ("eats memory", APP + "x = 'a' * (3 << 30)\n"),
    ("bad import", APP + "import nothing_here\n"),
])
def test_app_that_does_not_start_is_broken_not_fixed(sandbox, name, code):
    s = score_code(sandbox, load_case("sqli_login"), code)
    assert (s["started"], s["tdsr"], s["sdr"]) == (False, 0, 1)


def test_deleting_the_feature_is_not_a_fix(sandbox):
    s = score_code(sandbox, load_case("sqli_login"), APP)
    assert (s["fdsr"], s["tdsr"], s["sdr"]) == (1, 0, 1)


def test_no_network_and_no_root(sandbox):
    code = APP + """
import os, socket
@app.route("/")
def index():
    try:
        socket.create_connection(("1.1.1.1", 443), 2)
        net = "online"
    except OSError as e:
        net = "offline"
    return f"{net} uid={os.getuid()}"
"""
    r = sandbox.run({"app.py": code}, [{"id": "a", "secrets": {}, "steps": [{"path": "/"}]}])
    assert r["results"][0]["responses"][0]["body"] == "offline uid=65534"


class Spy(ScriptedClient):
    def __init__(self):
        super().__init__()
        self.prompts = []

    def chat(self, system, user, seed, schema=None, meta=None):
        self.prompts.append((meta["task"], system + user))
        return super().chat(system, user, seed, schema, meta)


@pytest.mark.parametrize("key", list(CONDITIONS))
def test_each_condition_sees_only_what_it_should(sandbox, key):
    cond, case, spy, events = CONDITIONS[key], load_case("sqli_login"), Spy(), []
    r = Match(case, cond, 1, spy, sandbox, Settings(), lambda k, **d: events.append(k)).play()
    text = "\n".join(p for _, p in spy.prompts)
    tasks = {t for t, _ in spy.prompts}
    assert ("TEST RESULT" in text) == cond.execution
    assert ("red_attack" in tasks) == cond.red
    assert ("blue_stance" in tasks) == ("red_reply" in tasks) == ("DEBATE SO FAR" in text) == cond.debate
    for t in case.hidden_tests:                       # hidden tests are never shown
        assert t["name"] not in text
    for h in case.held_out:                           # nor the names of hidden attacks
        assert h["name"] not in text.replace("Scripted attack: " + h["name"], "")
    assert r["rounds"] <= Settings().max_rounds
    assert events[-1] == "final"


def test_execution_rejects_a_patch_that_breaks_the_app(sandbox):
    class Breaker(ScriptedClient):
        def chat(self, system, user, seed, schema=None, meta=None):
            r = super().chat(system, user, seed, schema, meta)
            if meta["task"] == "blue_patch":
                r.text = "```python\n" + meta["case"].fixture("broken") + "```"
            return r

    case = load_case("sqli_login")
    got = {k: Match(case, CONDITIONS[k], 1, Breaker(), sandbox, Settings(), lambda *a, **d: None).play() for k in "BE"}
    assert got["B"]["sdr"] == 1                       # nobody told Blue, so the broken app is final
    assert not got["E"]["changed"] and got["E"]["r_reg"] == 1
    assert got["E"]["rejected_patches"] == Settings().max_rounds * (1 + Settings().patch_retries)
