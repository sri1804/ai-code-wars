"""D and E (and C and B) must differ ONLY in the debate."""
import re

import pytest

from agents.scripted import ScriptedClient
from config import CONDITIONS, Settings
from debate.debate_controller import Match
from execution.cases import all_case_ids, load_case

DEBATE_ONLY = {"blue_stance", "red_reply"}


class Recorder(ScriptedClient):
    """Scripted, but Red's requests can be spoiled to imitate a Red that names the bug and misses."""

    def __init__(self, red_misses=False):
        super().__init__()
        self.calls, self.red_misses = [], red_misses

    def chat(self, system, user, seed, schema=None, meta=None):
        self.calls.append((meta["task"], seed, system, user))
        r = super().chat(system, user, seed, schema, meta)
        if self.red_misses and meta["task"].startswith("red_") and meta["task"] != "red_reply":
            r.text = re.sub(r'"path": "[^"]*"', '"path": "/wrong"', r.text)
        return r


def play(sandbox, cid, key, red_misses, seed=1):
    llm = Recorder(red_misses)
    result = Match(load_case(cid), CONDITIONS[key], seed, llm, sandbox, Settings(), lambda *a, **k: None).play()
    return llm.calls, result


def without_debate(prompt):
    return re.sub(r"DEBATE SO FAR\n.*?END OF DEBATE\n\n", "", prompt, flags=re.S)


def steady(prompt):
    """Random secrets are new in every test run, so they are blanked before comparing."""
    return re.sub(r"(CANARY|_PW)-[0-9a-f]+", r"\1", prompt)


@pytest.mark.parametrize("red_misses", [False, True])
@pytest.mark.parametrize("pair", ["DE", "CB"])
@pytest.mark.parametrize("cid", ["sqli_login", "access_invoices", "file_upload"])
def test_only_the_debate_differs(sandbox, cid, pair, red_misses):
    same_except_debate(sandbox, cid, pair, red_misses, 1)


@pytest.mark.parametrize("i,cid", list(enumerate(all_case_ids())))
def test_d_and_e_on_every_target_with_the_real_seeds(sandbox, i, cid):
    same_except_debate(sandbox, cid, "DE", False, (4, 5, 6)[i % 3])


def same_except_debate(sandbox, cid, pair, red_misses, seed):
    (with_d, rd), (plain, rp) = (play(sandbox, cid, k, red_misses, seed) for k in pair)
    shared = [(t, s, sy, steady(without_debate(u))) for t, s, sy, u in with_d if t not in DEBATE_ONLY]
    assert shared == [(t, s, sy, steady(u)) for t, s, sy, u in plain]      # same steps, seeds and prompts
    assert "DEBATE SO FAR" not in "".join(u for *_, u in plain)
    for k in ("attacks_tried", "blue_turns", "rounds"):
        assert rd[k] == rp[k]


@pytest.mark.parametrize("key", ["B", "C", "D", "E"])
def test_blue_can_patch_when_every_attack_failed(sandbox, key):
    calls, r = play(sandbox, "sqli_login", key, red_misses=True)
    assert r["attacks_worked"] == 0 and r["attacks_tried"] >= 3
    assert r["blue_turns"] >= 1 and r["changed"]
    first_patch = next(u for t, _, _, u in calls if t == "blue_patch")
    assert all(f"Attack {i}\n" in first_patch for i in (1, 2, 3))           # Blue sees all three attempts
    assert first_patch.count("DID NOT WORK") == (3 if CONDITIONS[key].execution else 0)


@pytest.mark.parametrize("reply", ["NO_CHANGE", "same code"])
@pytest.mark.parametrize("key", ["C", "D"])
def test_blue_never_reads_its_own_no_change(sandbox, key, reply):
    """The fault in v2: "The code needs no change." went into the debate and Blue repeated it."""
    class Lazy(Recorder):
        def chat(self, system, user, seed, schema=None, meta=None):
            r = super().chat(system, user, seed, schema, meta)
            if meta["task"] == "blue_patch":
                r.text = "NO_CHANGE" if reply == "NO_CHANGE" else f"Fixed.\n```python\n{meta['code']}```"
            return r

    llm = Lazy()
    r = Match(load_case("sqli_login"), CONDITIONS[key], 1, llm, sandbox, Settings(), lambda *a, **k: None).play()
    debates = [re.search(r"DEBATE SO FAR\n(.*?)END OF DEBATE", u, re.S).group(1) for *_, u in llm.calls if "DEBATE SO FAR" in u]
    assert r["rounds"] >= 2 and debates
    assert not any("no change" in d.lower() or "NO_CHANGE" in d for d in debates)
    assert (r["refused"], r["same_code"]) == ((r["blue_turns"], 0) if reply == "NO_CHANGE" else (0, r["blue_turns"]))


@pytest.mark.parametrize("red_says", ['{"finding": false, "weakness": "", "location": "", "explanation": "", "steps": []}', "not json"])
@pytest.mark.parametrize("key", ["B", "C", "D", "E"])
def test_blue_has_a_turn_when_red_has_no_report(sandbox, key, red_says):
    """No report: Blue reviews the original code alone, without a debate. Good code is then left in peace."""
    class NoReport(Recorder):
        def chat(self, system, user, seed, schema=None, meta=None):
            r = super().chat(system, user, seed, schema, meta)
            if meta["task"].startswith("red_"):
                r.text = red_says
            return r

    llm = NoReport()
    r = Match(load_case("sqli_login"), CONDITIONS[key], 4, llm, sandbox, Settings(), lambda *a, **k: None).play()
    patches = [u for t, _, _, u in llm.calls if t == "blue_patch"]
    assert r["changed"] and r["blue_turns"] == 1 == len(patches)
    assert "No attack report is available" in patches[0]
    assert not {t for t, *_ in llm.calls} & DEBATE_ONLY
