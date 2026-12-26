"""Proves that the referee is right BEFORE any agent is scored.

App with a planted bug: the seen attack works on the original, every hidden attack works on the original
or on the weak patch, normal use passes, the good patch stops all attacks and keeps normal use, the weak
patch stops the seen attack but not all, the broken patch fails normal use.

App with no planted bug: no attack works, normal use passes, every attack DOES work on a version that we
opened on purpose (so the attacks are real tests), and the broken version fails normal use.
"""
from evaluation.result_scorer import score_code
from execution.cases import all_case_ids, load_case


def check_case(sandbox, case):
    bad = []
    s = score_code(sandbox, case, case.source)
    works = set(s["working_names"])
    if s["r_reg"] != 1:
        bad.append(f"original: normal use fails: {s['failed_tests']}")
    if case.planted:
        if s["seen_blocked"]:
            bad.append("original: the seen attack does not work")
        s = score_code(sandbox, case, case.fixture("reference"))
        if (s["r_att"], s["r_reg"]) != (0, 1):
            bad.append(f"good patch: attacks still work {s['working_names']}, failed tests {s['failed_tests']}")
        s = score_code(sandbox, case, case.fixture("weak"))
        if not s["seen_blocked"] or case.scripted_bypass not in s["working_names"] or s["r_reg"] != 1:
            bad.append(f"weak patch: working {s['working_names']}, failed tests {s['failed_tests']}")
        dead = {a["name"] for a in case.held_out} - works - set(s["working_names"])
    else:
        if works:
            bad.append(f"original: these attacks work but should not: {sorted(works)}")
        s = score_code(sandbox, case, case.fixture("opened"))
        dead = {a["name"] for a in [case.seen] + case.held_out} - set(s["working_names"])
    if dead:
        bad.append(f"attacks that never work: {sorted(dead)}")
    s = score_code(sandbox, case, case.fixture("broken"))
    if s["r_reg"] != 0 or not s["started"]:
        bad.append("broken patch: normal use should fail but passed")
    return bad


def check_all(sandbox, ids=None):
    return {i: check_case(sandbox, load_case(i)) for i in ids or all_case_ids()}
