"""Turns finished matches into the numbers and the report.

TDSR, FDSR, SDR and ASC follow RvB (arXiv 2601.19726, Appendix A.3):
  r_att = 1 if any fixed attack still works, r_reg = 1 if all normal-use tests pass
  TDSR = share with r_att = 0 and r_reg = 1 (and the app started in every check)     FDSR = share with r_att = 0
  SDR  = FDSR - TDSR                            ASC  = unique successful Red attacks
"""
import json
import math
from collections import defaultdict

from config import CONDITIONS
from execution.cases import load_case
from execution.exploit_runner import run_attacks

CONTRASTS = [
    ("D", "E", "MAIN QUESTION: debate added to the RvB-style loop"),
    ("C", "B", "debate, when nobody sees test results"),
    ("D", "C", "test results, with debate"),
    ("E", "B", "test results, without debate"),
    ("B", "A", "Red's attack report"),
]


T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145,
       2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045]


def paired_difference(runs, a, b, key="tdsr"):
    """Mean of (a - b) on matching target and seed, with a 95% t-interval over TARGETS.

    Repeated seeds on one target are not independent evidence, so each target gives one number.
    (v1 and v2 used a bootstrap, which gives too many false alarms with only 9 targets.)"""
    table = {(r["condition"], r["case"], r["seed"]): r[key] for r in runs}
    by_case = defaultdict(list)
    for (cond, case, seed), v in table.items():
        if cond == a and (b, case, seed) in table:
            by_case[case].append(v - table[(b, case, seed)])
    if len(by_case) < 2:
        return None
    x = [sum(v) / len(v) for v in by_case.values()]
    n, mean = len(x), sum(x) / len(x)
    sd = math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1))
    half = (T95[n - 2] if n <= 30 else 1.96) * sd / math.sqrt(n)
    return {"diff": mean, "low": mean - half, "high": mean + half, "targets": n, "pairs": sum(map(len, by_case.values()))}


def crossfire(sandbox, runs):
    """Every successful Red attack from ALL conditions is fired at EVERY final version.
    Fair, because each condition faces the same pool."""
    pool = defaultdict(dict)
    for r in runs:
        for a in r["red_attacks"]:
            pool[r["case"]][json.dumps(a["steps"], sort_keys=True)] = a
    cache = {}
    for r in runs:
        k = (r["case"], r["final_sha256"])
        if k not in cache:
            attacks = list(pool[r["case"]].values())
            res = run_attacks(sandbox, load_case(r["case"]), r["final_code"], attacks)
            cache[k] = sum(o.success for o in res)
        r["crossfire_hits"] = cache[k]
        r["crossfire_pool"] = len(pool[r["case"]])
    return runs


def _ratio(rs, top, bottom):
    d = sum(r[bottom] for r in rs)
    return sum(r[top] for r in rs) / d if d else None


def summarise(runs):
    out = {}
    for key in CONDITIONS:
        rs = [r for r in runs if r["condition"] == key]
        if not rs:
            continue
        n = len(rs)
        avg = lambda f: sum(f(r) for r in rs) / n
        tried = sum(r["accepted_patches"] + r["rejected_patches"] for r in rs)
        out[key] = {
            "name": CONDITIONS[key].name, "runs": n,
            "tdsr": avg(lambda r: r["tdsr"]), "fixed": sum(r["tdsr"] for r in rs),
            "fdsr": avg(lambda r: r["fdsr"]), "sdr": avg(lambda r: r["sdr"]),
            "seen_attack_blocked": avg(lambda r: r["seen_blocked"]),
            "crossfire_safe": avg(lambda r: r["crossfire_hits"] == 0) if all("crossfire_hits" in r for r in rs) else None,
            "regression_pass_rate": _ratio(rs, "tests_passed", "tests_total"),
            "attack_success_rate": _ratio(rs, "attacks_worked", "attacks_tried"),
            "asc_mean": avg(lambda r: r["asc"]),
            "reattack_success": _ratio(rs, "reattacks_worked", "reattacks_tried"),
            "patch_validity": sum(r["accepted_patches"] for r in rs) / tried if tried else None,
            "code_changed": avg(lambda r: r["changed"]), "attack_proven": avg(lambda r: r["asc"] > 0),
            "agreed": sum(r["agreed"] for r in rs), "agreed_no_patch": sum(r["agreed_no_patch"] for r in rs),
            "refused_mean": avg(lambda r: r["refused"]), "same_code_mean": avg(lambda r: r["same_code"]),
            "blue_turns_mean": avg(lambda r: r["blue_turns"]), "attacks_mean": avg(lambda r: r["attacks_tried"]),
            "invalid_replies_mean": avg(lambda r: r["invalid_replies"]),
            "rounds_mean": avg(lambda r: r["rounds"]), "llm_calls_mean": avg(lambda r: r["llm_calls"]),
            "tokens_mean": avg(lambda r: r["prompt_tokens"] + r["output_tokens"]),
        }
    return out


def pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def write_report(folder, manifest, runs, errors):
    summary = summarise(runs)
    contrasts = {f"{a}-{b}": paired_difference(runs, a, b) for a, b, _ in CONTRASTS}
    (folder / "metrics.json").write_text(json.dumps({"manifest": manifest, "conditions": summary,
                                                     "contrasts_tdsr": contrasts, "unscored_runs": errors}, indent=2),
                                         encoding="utf-8")
    cases, seeds = sorted({r["case"] for r in runs}), sorted({r["seed"] for r in runs})
    L = ["# AI Code Wars: results", ""]
    if manifest["backend"] == "scripted":
        L += ["> **These are NOT results.** They come from fixed answers used to test the pipeline. "
              "The scores were decided in advance and say nothing about debate or about any model.", ""]
    L += [f"Model: `{manifest['model'].get('model')}` (digest `{str(manifest['model'].get('digest'))[:12]}`), "
          f"sandbox: {manifest['sandbox']}, targets: {len(cases)}, seeds: {len(seeds)}, "
          f"scored matches: {len(runs)}, unscored after sandbox errors: {errors}", "",
          "## Final code, checked with the same hidden attacks and tests for every condition", "",
          "| Condition | Matches | Bug fixed and app works (TDSR) | FDSR | SDR | Seen attack blocked | Safe in crossfire | Normal-use tests passed |",
          "|---|---|---|---|---|---|---|---|"]
    for k, m in summary.items():
        L.append(f"| {k}. {m['name']} | {m['runs']} | **{m['fixed']} of {m['runs']}** ({pct(m['tdsr'])}) | {pct(m['fdsr'])} | "
                 f"{pct(m['sdr'])} | {pct(m['seen_attack_blocked'])} | {pct(m['crossfire_safe'])} | {pct(m['regression_pass_rate'])} |")
    L += ["", "If *seen attack blocked* is much higher than *FDSR*, patches stop one payload but not the real weakness.", "",
          "## What each part adds (difference in TDSR, same target and seed)", "",
          "| Comparison | What it shows | Difference | 95% interval | Targets / pairs |", "|---|---|---|---|---|"]
    for a, b, what in CONTRASTS:
        d = contrasts[f"{a}-{b}"]
        if d:
            verdict = "" if d["low"] > 0 or d["high"] < 0 else " (includes 0: no clear effect)"
            L.append(f"| {a} minus {b} | {what} | {100 * d['diff']:+.0f} points | {100 * d['low']:+.0f} to {100 * d['high']:+.0f}{verdict} | {d['targets']} / {d['pairs']} |")
    L += ["", "The intervals use one number per target. With only 9 targets, just a large effect can show, and 'no clear effect' does not mean 'no effect'.", "",
          "## How the matches went", "",
          "| Condition | Attacks per match | Blue turns per match | Blue said NO_CHANGE | Blue sent the same code back | Red proved the bug | Blue changed the code | Attack success rate | ASC per match | Attacks that beat a patch | Patch validity | Invalid replies | Rounds | Model calls | Tokens per match |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, m in summary.items():
        L.append(f"| {k} | {m['attacks_mean']:.1f} | {m['blue_turns_mean']:.1f} | {m['refused_mean']:.1f} | {m['same_code_mean']:.1f} | {pct(m['attack_proven'])} | {pct(m['code_changed'])} | {pct(m['attack_success_rate'])} | {m['asc_mean']:.1f} | {pct(m['reattack_success'])} | {pct(m['patch_validity'])} | "
                 f"{m['invalid_replies_mean']:.1f} | {m['rounds_mean']:.1f} | {m['llm_calls_mean']:.1f} | {m['tokens_mean']:,.0f} |")
    L += ["", "No interval is given for a single condition, because matches on the same target are not independent. "
          "The main result is the paired comparison above.", ""]
    for k in summary:
        if CONDITIONS[k].debate:
            m = summary[k]
            L.append(f"- {k}: Blue accepted Red's claim in {m['agreed']} rounds and did not change the code in {m['agreed_no_patch']} of them "
                     "(this does not check whether the claim was right).")
    longest = max(r["max_prompt_tokens"] for r in runs)
    room = manifest["settings"]["num_ctx"] - manifest["settings"]["num_predict"]
    L += ["", f"Longest prompt: {longest:,} tokens. Room for prompts: {room:,}. "
          + ("No prompt was cut." if longest < room else "**WARNING: some prompts may have been cut.**")]
    L += ["", "## TDSR by target", "", "| Target | " + " | ".join(summary) + " |", "|---|" + "---|" * len(summary)]
    for c in cases:
        cells = []
        for k in summary:
            rs = [r["tdsr"] for r in runs if r["case"] == c and r["condition"] == k]
            cells.append(f"{sum(rs)}/{len(rs)}" if rs else "-")
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    (folder / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return folder / "report.md"
