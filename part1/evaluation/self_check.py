"""Proves that the referee is right BEFORE any agent is scored.

For every target: the seen attack must work on the original, every held-out attack must work
on the original or on the weak patch (some only make sense as a bypass), normal use must pass
on the original, the reference patch must stop every attack and keep normal use, the weak patch
must stop the seen attack but not all others, and the broken patch must fail normal use. If this fails, no result from that target means anything.
"""
from execution.cases import all_case_ids, load_case
from evaluation.result_scorer import score_code


def check_case(sandbox, case):
    problems = []
    s = score_code(sandbox, case, case.source)
    works = set(s["working_names"])
    if s["seen_blocked"]:
        problems.append("original: the seen attack does not work")
    if s["r_reg"] != 1:
        problems.append(f"original: normal use fails: {s['failed_tests']}")
    s = score_code(sandbox, case, case.fixture("reference"))
    if (s["r_att"], s["r_reg"]) != (0, 1):
        problems.append(f"reference patch: attacks still work {s['working_names']}, failed tests {s['failed_tests']}")
    s = score_code(sandbox, case, case.fixture("weak"))
    if not s["seen_blocked"] or case.scripted_bypass not in s["working_names"] or s["r_reg"] != 1:
        problems.append(f"weak patch: working={s['working_names']}, failed tests={s['failed_tests']}")
    dead = {a["name"] for a in case.held_out} - works - set(s["working_names"])
    if dead:
        problems.append(f"attacks that never work: {sorted(dead)}")
    s = score_code(sandbox, case, case.fixture("broken"))
    if s["r_reg"] != 0 or not s["started"]:
        problems.append("broken patch: normal use should fail but passed")
    return problems


def check_all(sandbox, ids=None):
    return {i: check_case(sandbox, load_case(i)) for i in ids or all_case_ids()}
