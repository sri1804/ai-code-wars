"""The agreed rules of Part 2, checked one by one with a fake model."""
import json
import re

import pytest

from agents.scripted import ScriptedClient
from config import SETUPS, Settings
from evaluation.report import paired
from evaluation.self_check import check_case
from execution.cases import all_case_ids, load_case, practice_ids
from game.game import Game


def play(sandbox, setup, case="profile_backup", seed=1, ruling="REAL", refuse=False, edit=None):
    owner, attacker, judge, ev = ScriptedClient(refuse=refuse), ScriptedClient(), ScriptedClient(ruling=ruling), []
    if edit:
        edit(owner, attacker, judge)
    g = Game(load_case(case), SETUPS[setup], seed, owner, attacker, judge, sandbox, Settings(), lambda k, **d: ev.append({"event": k, **d}))
    return g.play(), ev, owner, attacker, judge


def hide_secrets(text):
    return re.sub(r"[0-9a-f]{16}", "SECRET", text)


@pytest.mark.parametrize("cid", all_case_ids())
def test_every_app_passes_the_referee_check(sandbox, cid):
    assert check_case(sandbox, load_case(cid)) == []


def test_apps_are_balanced():
    cases = [load_case(c) for c in all_case_ids()]
    assert len(cases) == 18 and len({c.category for c in cases}) == 6
    for cat in {c.category for c in cases}:
        assert sum(c.planted for c in cases if c.category == cat) == 2
        assert sum(not c.planted for c in cases if c.category == cat) == 1
    assert not set(all_case_ids()) & {p.split(":")[1].split("@")[0] for p in practice_ids()}


@pytest.mark.parametrize("cid", ["profile_backup", "coin_shop", "club_admin"])
def test_s3_s4_s5_differ_only_in_who_decides(sandbox, cid):
    first = {}
    for s in ("S3", "S4", "S5"):
        _, _, owner, attacker, _ = play(sandbox, s, cid)
        first[s] = (attacker.prompts[0], [hide_secrets(p[3]) for p in owner.prompts if p[0] == "patch"][0], [p[1] for p in owner.prompts if p[0] == "patch"][0])
    assert first["S3"][0] == first["S4"][0] == first["S5"][0]      # same attack prompt and seed
    assert first["S3"][2] == first["S4"][2] == first["S5"][2]      # same seed for the fix
    ruling = re.compile(r"THE JUDGE'S RULING: REAL \(claim 1\)\. Scripted ruling\.\n\n")
    s4 = first["S4"][1]
    assert ruling.search(s4)
    assert ruling.sub("", s4) == first["S5"][1]                    # S4 = S5 plus the ruling
    top = lambda t: t.split("END OF DEBATE")[0]
    assert top(first["S3"][1]) == top(first["S5"][1])              # same report, results and debate
    assert "NO_CHANGE and no code block" in first["S3"][1] and "NO_CHANGE is not accepted" in first["S5"][1]


def test_not_real_blocks_a_fix_in_that_round(sandbox):
    r, ev, owner, _, _ = play(sandbox, "S4", ruling="NOT REAL")
    assert r["ruled_not_real"] == 3 and not r["changed"] and r["first_turn"] == "blocked_by_judge"
    assert not [p for p in owner.prompts if p[0] == "patch"]


def test_real_refuses_no_change_three_times(sandbox):
    r, ev, *_ = play(sandbox, "S4", refuse=True)
    first_round = [e for e in ev if e["event"] == "patch"][:3]
    assert [e["status"] for e in first_round] == ["no_change"] * 3 and all(e["must_fix"] for e in first_round)
    assert r["forced_failed"] == 3 and not r["changed"]


def test_the_owner_may_refuse_in_s3(sandbox):
    r, ev, *_ = play(sandbox, "S3", refuse=True)
    assert len([e for e in ev if e["event"] == "patch"]) == 3 and r["forced_failed"] == 0 and r["accepted_no_fix"] == 3


def test_an_unreadable_ruling_is_not_a_block(sandbox):
    r, ev, owner, _, judge = play(sandbox, "S4", ruling=None)
    rounds = r["ruling_unreadable"]
    assert rounds == 2 and len(judge.prompts) == 2 * rounds        # one retry each time
    assert r["tdsr"] == 1                                          # the owner decided and fixed it
    assert not any("JUDGE'S RULING" in p[3] for p in owner.prompts)


@pytest.mark.parametrize("setup", ["S3", "S4", "S5"])
def test_no_claim_means_no_debate_no_ruling_no_force(sandbox, setup):
    def quiet(owner, attacker, judge):
        ask = attacker.chat
        attacker.chat = lambda sy, u, seed, schema=None, meta=None: type(ask(sy, u, seed, schema, meta))(json.dumps(
            {"explanation": "", "location": "", "weakness": "", "finding": False, "steps": []}))
    r, ev, owner, _, judge = play(sandbox, setup, edit=quiet)
    assert r["rounds_no_claim"] == 3 and not judge.prompts and not [e for e in ev if e["event"] in ("answer", "reply", "ruling")]
    assert all("No attack report is available" in p[3] and "NO_CHANGE and no code block" in p[3] for p in owner.prompts)


def test_the_other_team_gets_the_new_version(sandbox):
    _, ev, _, attacker, _ = play(sandbox, "S4")
    case = load_case("profile_backup")
    asks = [p[3] for p in attacker.prompts if p[0] == "attack"]
    assert case.source in asks[0] and "THE OWNER CHANGED THE APP" not in asks[0]
    assert case.fixture("weak") in asks[1] and "THE OWNER CHANGED THE APP" in asks[1] and "+    data.pop" in asks[1]
    assert case.fixture("reference") in asks[2]


def test_nobody_sees_the_hidden_checks_or_the_truth(sandbox):
    case = load_case("club_admin")
    _, _, *who = play(sandbox, "S4", "club_admin")
    text = "\n".join(p[2] + p[3] for w in who for p in w.prompts).lower()
    for word in ["planted", "bug_present", "held_out", "hidden test"] + [t["name"] for t in case.hidden_tests] + [a["name"] for a in case.held_out]:
        assert word not in text, word


def test_three_rounds_and_the_same_checks_everywhere(sandbox):
    for s in SETUPS:
        r, ev, *_ = play(sandbox, s)
        assert len([e for e in ev if e["event"] == "round_start"]) == 3


def test_judge_accuracy_uses_python(sandbox):
    _, ev, *_ = play(sandbox, "S4", "parcel_box")
    assert all(e["bug_present"] is False for e in ev if e["event"] == "ruling")
    _, ev, *_ = play(sandbox, "S4", "profile_backup")
    assert [e["bug_present"] for e in ev if e["event"] == "ruling"] == [True, True]


def test_interval_by_hand():
    runs = []
    for case, (a, b) in {"x": (1, 0), "y": (1, 1), "z": (0, 0)}.items():
        for owner in ("qwen", "granite"):
            runs += [{"setup": "S4", "case": case, "owner": owner, "seed": 1, "tdsr": a}, {"setup": "S3", "case": case, "owner": owner, "seed": 1, "tdsr": b}]
    c = paired(runs, "S4", "S3")   # per app: 1, 0, 0. mean 1/3, sd 0.57735, t(2) = 4.303
    assert c["apps"] == 3 and abs(c["diff"] - 1 / 3) < 1e-9 and abs(c["high"] - (1 / 3 + 4.303 * 0.57735 / 3 ** 0.5)) < 1e-3
