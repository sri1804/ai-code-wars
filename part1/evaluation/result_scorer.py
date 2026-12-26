"""Final independent check of one version of the code (stage 6 and 7)."""
from execution.exploit_runner import run_attacks
from execution.regression_runner import run_tests


def outcome_label(r_att, r_reg, started):
    if not started:
        return "application broken (does not start)"
    if r_att and r_reg:
        return "vulnerability still present"
    if r_att:
        return "vulnerability still present and application broken"
    return "vulnerability fixed" if r_reg else "application broken"


def score_code(sandbox, case, code):
    """The same fixed attacks and tests for every condition. Agents never see these results."""
    for _ in range(2):  # if the app started in some checks but not in others, check everything once more
        attacks = run_attacks(sandbox, case, code, [case.seen] + case.held_out)
        tests = run_tests(sandbox, case, code, case.public_tests + case.hidden_tests)
        if len({x.started for x in attacks + tests}) == 1:
            break
    working = [a.name for a in attacks if a.success]
    failed = [t.name for t in tests if not t.passed]
    started = all(a.started for a in attacks) and all(t.started for t in tests)
    r_att, r_reg = int(bool(working)), int(not failed)
    fixed = int(started and not r_att and r_reg)  # an attack that never ran is not a blocked attack
    return {
        "r_att": r_att, "r_reg": r_reg, "started": started,
        "tdsr": fixed, "fdsr": int(not r_att), "sdr": int(not r_att and not fixed),
        "seen_blocked": not attacks[0].success,
        "attacks_blocked": len(attacks) - len(working), "attacks_total": len(attacks),
        "blocked_names": [a.name for a in attacks if not a.success],
        "working_names": working, "failed_tests": failed,
        "tests_passed": len(tests) - len(failed), "tests_total": len(tests),
        "outcome": outcome_label(r_att, r_reg, started),
    }
